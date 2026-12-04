#!/usr/bin/env python3
"""Approved inputs gate; success is not a build."""
import argparse
import hashlib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "test"))
from validate import validate_manifest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from anna_vendor_audit import OREO_ACDB_SHA256

ROOT = Path(__file__).resolve().parents[2]

def load():
    profile = ROOT / "manifests/build-profile.json"
    lock = ROOT / "manifests/resolved.xml"
    if not profile.is_file() or not lock.is_file():
        raise ValueError("M-approved build-profile.json and resolved.xml are absent")
    p = json.loads(profile.read_text())
    if p.get("status") != "APPROVED" or not p.get("approval_ref"):
        raise ValueError("M approval missing")
    if hashlib.sha256(lock.read_bytes()).hexdigest() != p.get("manifest_sha256"):
        raise ValueError("manifest SHA256 mismatch")
    expected = validate_manifest(lock)
    for key in ("lunch", "kernel_target", "rom_target", "audio_modules", "vendor_manifest_sha256"):
        if not p.get(key):
            raise ValueError("missing approved field: " + key)
    if not re.fullmatch(r"lineage_anna(?:-[A-Za-z0-9_]+)?-userdebug", p["lunch"]):
        raise ValueError("unexpected anna lunch target")
    if p["kernel_target"] not in ("kernel", "bootimage") or p["rom_target"] not in ("bacon", "otapackage"):
        raise ValueError("unexpected approved target")
    if not isinstance(p["audio_modules"], list) or not all(re.fullmatch(r"[A-Za-z0-9_.@+-]+", x) for x in p["audio_modules"]):
        raise ValueError("invalid audio modules")
    return p, expected

def check_workspace(workspace, expected, vendor_manifest, profile):
    with tempfile.TemporaryDirectory() as d:
        snapshot = Path(d) / "resolved.xml"
        subprocess.run(["repo", "manifest", "-r", "-o", str(snapshot)], cwd=workspace, check=True)
        actual = validate_manifest(snapshot)
    if actual != expected:
        raise ValueError("workspace manifest differs from approved lock")
    for path, (_, sha) in expected.items():
        checkout = workspace / path
        if not checkout.resolve().is_relative_to(workspace):
            raise ValueError("checkout escapes workspace")
        head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=checkout, text=True).strip()
        if head != sha:
            raise ValueError("checkout revision mismatch: " + path)
        if subprocess.check_output(["git", "status", "--porcelain", "--untracked-files=normal"], cwd=checkout):
            raise ValueError("dirty project checkout: " + path)
    if not (workspace / "device/lge/anna/AndroidProducts.mk").is_file():
        raise ValueError("anna product not integrated")
    if not (workspace / "build/envsetup.sh").is_file():
        raise ValueError("Android build environment missing")
    if not vendor_manifest or not vendor_manifest.is_file():
        raise ValueError("C-approved private vendor hash manifest required")
    if hashlib.sha256(vendor_manifest.read_bytes()).hexdigest() != profile.get("vendor_manifest_sha256"):
        raise ValueError("private vendor manifest does not match approval")
    records = json.loads(vendor_manifest.read_text())
    if not isinstance(records, dict) or not records:
        raise ValueError("empty vendor hash manifest")
    # The audio product copies exactly these Q8 files, not V20 calibration.
    # Reuse the existing approved vendor manifest and its hash verification.
    for relative, sha in OREO_ACDB_SHA256.items():
        path = "vendor/lge/anna/proprietary/" + relative
        if records.get(path) != sha:
            raise ValueError("Q8 calibration missing or not S4-pinned: " + relative)
    for path, sha in records.items():
        p = workspace / path
        if not path.startswith("vendor/lge/") or not p.resolve().is_relative_to(workspace / "vendor/lge") or not p.is_file() or p.is_symlink():
            raise ValueError("private vendor input missing or unsafe")
        with p.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != sha:
                raise ValueError("private vendor hash mismatch")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--workspace", type=Path)
    ap.add_argument("--vendor-manifest", type=Path)
    ap.add_argument("--field", choices=["lunch", "kernel_target", "rom_target", "audio_modules"])
    a = ap.parse_args()
    try:
        p, expected = load()
        if a.workspace:
            check_workspace(a.workspace.resolve(), expected, a.vendor_manifest, p)
        if a.field:
            val = p[a.field]
            print("\n".join(val) if isinstance(val, list) else val)
        else:
            print("STATIC_VERIFIED: approved input checks only; build NOT_EXERCISED")
    except (ValueError, KeyError, TypeError, OSError, subprocess.CalledProcessError) as e:
        print("BLOCKED: " + str(e), file=sys.stderr)
        sys.exit(2)
