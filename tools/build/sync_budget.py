#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Resume a real shallow repo checkout, stopping before exhausting backing storage.

Only sync missing projects; never force-reset a local downstream checkout.
This is storage management, not an install approval or a compiler test.
"""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import sys
import time

GIB = 1024 ** 3
RESERVE = 50 * GIB
STOP = 55 * GIB
PS = r'''$ErrorActionPreference="Stop";
$d=@(Get-ItemProperty "HKCU:\Software\Microsoft\Windows\CurrentVersion\Lxss\*" |
Where-Object {$_.DistributionName -eq "__DISTRO__"});
if($d.Count -ne 1){throw "Unknown distro"};
if($d[0].BasePath -match "([A-Za-z]):\\"){(Get-PSDrive -Name $Matches[1]).Free}
else{throw "Unknown volume"}'''

def command(*args):
    return subprocess.check_output(args, text=True).strip()

def capacity():
    linux = shutil.disk_usage(".").free
    physical = linux
    if "microsoft" in Path("/proc/sys/kernel/osrelease").read_text().lower():
        if command("findmnt", "-n", "-o", "SOURCE", "--target", ".") != command(
            "findmnt", "-n", "-o", "SOURCE", "--target", "/"
        ):
            raise RuntimeError("WSL workspace is not on identified distro root")
        distro = os.environ.get("WSL_DISTRO_NAME", "")
        if not re.fullmatch(r"[A-Za-z0-9._-]+", distro):
            raise RuntimeError("Unknown WSL distro")
        ps = shutil.which("powershell.exe") or "/mnt/c/Windows/System32/WindowsPowerShell/v1.0/powershell.exe"
        raw = subprocess.check_output(
            [ps, "-NoProfile", "-NonInteractive", "-Command", PS.replace("__DISTRO__", distro)],
            timeout=15,
        ).decode("utf-8", errors="strict").replace("\x00", "").strip("\ufeff \r\n")
        if not raw.isdecimal():
            raise RuntimeError("Invalid physical backing capacity")
        physical = int(raw)
    return {"linux_free_bytes": linux, "physical_free_bytes": physical,
            "available_bytes": min(linux, physical)}

def projects(all_projects):
    args = ["repo", "list", "-p"]
    if all_projects:
        args.append("-a")
    result = set(command(*args).splitlines())
    # repo list can include failed bare clones (observed on WebView LFS).
    # A real worktree must at least have its own .git entry.
    return result if all_projects else {p for p in result if (Path(p) / ".git").exists()}

def stop_child(proc):
    if proc.poll() is None:
        os.killpg(proc.pid, signal.SIGTERM)
        try:
            proc.wait(timeout=15)
        except subprocess.TimeoutExpired:
            os.killpg(proc.pid, signal.SIGKILL)
            proc.wait()

def run_budgeted(args, seconds=0):
    initial = capacity()
    print("Storage:", json.dumps(initial), flush=True)
    if initial["available_bytes"] <= STOP:
        print("BLOCKED: near 50 GiB backing reserve", flush=True)
        return 73
    proc = subprocess.Popen(args, start_new_session=True)
    start = time.monotonic()
    try:
        while proc.poll() is None:
            if seconds and time.monotonic() - start >= seconds:
                print("PAUSED: explicit work-window limit; resume missing projects", flush=True)
                return 75
            if capacity()["available_bytes"] <= STOP:
                print("BLOCKED: approaching physical/Linux disk reserve", flush=True)
                return 73
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                pass
        return proc.returncode
    finally:
        stop_child(proc)

def interrupt(signum, _frame):
    raise KeyboardInterrupt("signal " + str(signum))

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--batch", type=int, default=32)
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--max-batches", type=int, default=0)
    ap.add_argument("--seconds", type=int, default=0, help="total invocation work window; zero means no limit")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--run", nargs=argparse.REMAINDER, help="run a foreground build command under the same storage guard")
    args = ap.parse_args()
    signal.signal(signal.SIGTERM, interrupt)
    if args.check:
        print(json.dumps(capacity(), indent=2))
        return 0
    if args.run:
        return run_budgeted(args.run, args.seconds)
    if not 1 <= args.batch <= 128 or not 1 <= args.jobs <= 8 or min(args.max_batches, args.seconds) < 0:
        ap.error("invalid batch, jobs or work-window limit")
    wanted = projects(True)
    if not wanted:
        raise RuntimeError("Empty repo project list")
    started = time.monotonic()
    # Existing checkout paths are never fetched/reset by this helper. The
    # surrounding sync.sh checks the exact pin/dirty state for ANNA projects.
    # A successful final full manifest export independently verifies every HEAD.
    for index in range(args.max_batches or len(wanted)):
        present = projects(False)
        missing = sorted(wanted - present)
        print(f"repo checkout: {len(wanted & present)}/{len(wanted)} projects", flush=True)
        if not missing:
            return 0
        remaining = 0
        if args.seconds:
            remaining = int(args.seconds - (time.monotonic() - started))
            if remaining <= 0:
                return 75
        batch = missing[:args.batch]
        rc = run_budgeted(
            ["repo", "sync", "-c", "--no-tags", "--no-manifest-update",
             "--fail-fast", "-j" + str(args.jobs), *batch], remaining)
        if rc:
            return rc
    return 0 if wanted <= projects(False) else 75

if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError, KeyboardInterrupt) as exc:
        print("BLOCKED:", exc, file=sys.stderr)
        sys.exit(2)
