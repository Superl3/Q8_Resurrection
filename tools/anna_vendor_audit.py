#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Offline Q8 seed and calibration audit; never packages the stock primary HAL."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import tempfile

FINGERPRINT = "lge/anna_lgu_kr/anna:8.0.0/OPR1.170623.032/191161746dab3:user/release-keys"
LIST = Path(__file__).resolve().parents[1] / "device/lge/anna/proprietary-files.txt"
# S4 PR #10, d616da3c13a13869284ed7a3af180e4ad5aa28ac,
# reports/firmware/X800L20a/audio-diff.json: raw seed file SHA-256.
# 20a is a separately identified offline reference, not the 20j runtime baseline.
OREO_KDZ_SHA256 = "ccbc51bd8a3db3b7b2b0df2f0dc212255417e976b09c1c29cdaba80c3075314d"
OREO_FINGERPRINT = "lge/anna_lgu_kr/anna:8.0.0/OPR1.170623.032/1824012197543:user/release-keys"
OREO_SEED_SHA256 = {
    "vendor/lib/hw/audio.primary.msm8996.so": "fa500e5da01426e71606d7ceacea2b6338278f56ef8a4145c5bc366dba586b23",
    "vendor/lib64/hw/audio.primary.msm8996.so": "154cc5846d25d172b6e8e1d0d15ecbf261dc7e0f8b8ba194c8fe7eec29356294",
    "vendor/etc/audio_policy_configuration.xml": "eba15d9640a20c425699e61144dd79ce290193fca0f0aef27d148a7135056655",
    "vendor/etc/audio_policy.conf": "ca9007e72d3b12b85f1c7e269c1cf3deea4775d0ccada5dd841c6f5999e67dde",
    "vendor/etc/audio_platform_info.xml": "0a17c7216b6b90115ae204433370346545b66540c30be086647d70fd3df4b682",
    "vendor/etc/mixer_paths_tasha.xml": "1a64d2a18b477cc2d628c08d8d54710db0843b6094410cd234364979cf07444c"
}


# Raw hashes from actual S4 X800L20a vendor/etc/acdbdata.
OREO_ACDB_SHA256 = {
    "vendor/etc/acdbdata/Bluetooth_cal.acdb": "5327cf28d5b30ac5a017649c4c5e7dfe060a108c7c67f70ab8a4e3526ebfa77f",
    "vendor/etc/acdbdata/General_cal.acdb": "0b90ebbad2427102b42887c6fa1305ba51a008d39366e5b1c836d23b9201a36e",
    "vendor/etc/acdbdata/Global_cal.acdb": "819453ec8e7ff87586849e0bbae0e8062a18ec512506aad40f1e0a66efb3b1af",
    "vendor/etc/acdbdata/Handset_cal.acdb": "26a706e87951a2cfb2c4795fb607b285ac78cc55a5e84952e7e973c807122744",
    "vendor/etc/acdbdata/Hdmi_cal.acdb": "ccb2cc6d7b70a5915165008c3aca25e15a3a1fae4f29fc0f2d9c517e89f79a0b",
    "vendor/etc/acdbdata/Headset_cal.acdb": "2b43362ea18593e109e16b1a5ac3a26ba26647d01e2144ceebae3e86f79c4628",
    "vendor/etc/acdbdata/Speaker_cal.acdb": "1c63dd1ed5c1757a0b037671c7f459d04f95b4de5848f95319c2e70e970ada39"
}

def inventory_paths(args):
    if args.kind == "calibration":
        if args.firmware != "X800L20a":
            raise ValueError("calibration requires the verified X800L20a reference")
        return sorted(OREO_ACDB_SHA256)
    return entries()


def identity(args):
    if args.firmware == "X800L20a":
        if args.expected_kdz_sha256.lower() != OREO_KDZ_SHA256:
            raise ValueError("X800L20a requires the exact S4 KDZ SHA-256")
        if set(entries()) != set(OREO_SEED_SHA256):
            raise ValueError("S4 seed inventory changed; new evidence required")
        return OREO_FINGERPRINT
    if args.kind == "calibration":
        raise ValueError("calibration requires the verified X800L20a reference")
    return FINGERPRINT


def check_seed(firmware, name, sha, kind="seed"):
    expected = OREO_ACDB_SHA256 if kind == "calibration" else OREO_SEED_SHA256
    if firmware == "X800L20a" and expected.get(name) != sha:
        raise ValueError("S4 seed hash mismatch: " + name)



def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def inside(root, relative):
    rel = PurePosixPath(relative)
    if rel.is_absolute() or ".." in rel.parts:
        raise ValueError("unsafe relative path: " + relative)
    path = (root / rel).resolve(strict=True)
    if not path.is_relative_to(root):
        raise ValueError("path escapes root: " + relative)
    return path


def entries():
    paths = [line.strip() for line in LIST.read_text().splitlines()
             if line.strip() and not line.lstrip().startswith("#")]
    if len(paths) != len(set(paths)) or any(
            not re.fullmatch(r"vendor/[A-Za-z0-9_./-]+", p)
            or ".." in PurePosixPath(p).parts for p in paths):
        raise ValueError("invalid seed inventory")
    return paths


def elf(path, bits):
    data = subprocess.run(["readelf", "-h", "-d", "--dyn-syms", "--wide", str(path)],
                          check=True, text=True, capture_output=True,
                          env={**os.environ, "LC_ALL": "C"}).stdout
    cls = re.search(r"Class:\s+(ELF\d+)", data)
    machine = re.search(r"Machine:\s+([^\n]+)", data)
    kind = re.search(r"^\s*Type:[ \t]+(\S+)", data, re.MULTILINE)
    encoding = re.search(r"^\s*Data:[ \t]+([^\n]+)", data, re.MULTILINE)
    expected = "AArch64" if bits == 64 else "ARM"
    if not cls or cls.group(1) != f"ELF{bits}" or not machine or machine.group(1).strip() != expected:
        raise ValueError("unexpected ELF ABI: " + path.name)
    if not kind or kind.group(1) != "DYN" or not encoding or "little endian" not in encoding.group(1):
        raise ValueError("expected little-endian ET_DYN: " + path.name)
    return {"class": cls.group(1), "machine": expected,
            "needed": sorted(set(re.findall(r"\(NEEDED\).*?\[([^\]]+)\]", data))),
            "undefined_symbols": sorted(set(re.findall(r"\bUND[ \t]+(\S+)", data)))}


def extract(args):
    fingerprint = identity(args)
    root = args.root.resolve(strict=True)
    vendor = inside(root, args.vendor_root)
    if not vendor.is_dir():
        raise ValueError("vendor root is not a directory")
    kdz_hash = digest(args.kdz)
    if kdz_hash != args.expected_kdz_sha256.lower():
        raise ValueError("KDZ SHA-256 mismatch")
    prop = inside(root, args.build_prop).read_text(errors="strict")
    fingerprints = [line.split("=", 1)[1].strip() for line in prop.splitlines()
                    if line.startswith("ro.build.fingerprint=")]
    if fingerprints != [fingerprint]:
        raise ValueError("stock fingerprint mismatch or ambiguous")
    out = args.out.resolve()
    if out.exists() or any((p / ".git").exists() for p in (out, *out.parents)):
        raise ValueError("output must be new and outside a Git worktree")
    if not out.parent.is_dir():
        raise ValueError("output parent must exist")
    with tempfile.TemporaryDirectory(dir=out.parent, prefix=".anna-audit-") as temp:
        stage = Path(temp) / "result"
        stage.mkdir(mode=0o700)
        records = []
        for name in inventory_paths(args):
            src = inside(vendor, name.removeprefix("vendor/"))
            if not src.is_file():
                raise ValueError("not a file: " + name)
            dest = stage / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dest)
            record = {"path": name, "sha256": digest(dest), "size": dest.stat().st_size}
            check_seed(args.firmware, name, record["sha256"], args.kind)
            if record["sha256"] != digest(src):
                raise ValueError("source changed during copy: " + name)
            if name.endswith(".so"):
                record["elf"] = elf(dest, 64 if name.startswith("vendor/lib64/") else 32)
            records.append(record)
        report = {"firmware": args.firmware, "kind": args.kind, "fingerprint": fingerprint, "kdz_sha256": kdz_hash,
                  "provenance": "unpack-to-KDZ linkage NOT verified by this tool",
                  "files": records}
        (stage / "audit.json").write_text(json.dumps(report, indent=2) + "\n")
        if out.exists():
            raise ValueError("output already exists")
        stage.rename(out)
    print(f"Extracted and hashed {len(records)} {args.kind} files; not runtime compatibility.")


def verify(args):
    fingerprint = identity(args)
    root = args.out.resolve(strict=True)
    report = json.loads(inside(root, "audit.json").read_text())
    records = report["files"]
    if (report.get("kind", "seed") != args.kind or
            report.get("firmware", "X800L20j") != args.firmware or
            report["fingerprint"] != fingerprint or
            report["kdz_sha256"] != args.expected_kdz_sha256.lower()):
        raise ValueError("audit identity mismatch")
    if sorted(r["path"] for r in records) != sorted(inventory_paths(args)):
        raise ValueError("audit inventory mismatch")
    for r in records:
        path = inside(root, r["path"])
        check_seed(args.firmware, r["path"], r["sha256"], args.kind)
        if path.stat().st_size != r["size"] or digest(path) != r["sha256"]:
            raise ValueError("file verification failed: " + r["path"])
        if r["path"].endswith(".so"):
            if elf(path, 64 if r["path"].startswith("vendor/lib64/") else 32) != r["elf"]:
                raise ValueError("ELF inventory mismatch: " + r["path"])
    print(f"Verified {len(records)} files against local audit; not runtime compatibility.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for cmd in ("extract", "verify"):
        sub = commands.add_parser(cmd)
        sub.add_argument("--out", type=Path, required=True)
        sub.add_argument("--expected-kdz-sha256", required=True)
        sub.add_argument("--kind", choices=("seed", "calibration"), default="seed")
        sub.add_argument("--firmware", choices=("X800L20j", "X800L20a"), default="X800L20j",
                         help="explicit offline reference; 20a requires the exact S4 KDZ and seed hashes")
        if cmd == "extract":
            sub.add_argument("--kdz", type=Path, required=True)
            sub.add_argument("--root", type=Path, required=True)
            sub.add_argument("--vendor-root", required=True)
            sub.add_argument("--build-prop", required=True)
    args = parser.parse_args()
    if not re.fullmatch(r"[0-9a-fA-F]{64}", args.expected_kdz_sha256):
        parser.error("expected KDZ SHA-256 must have 64 hexadecimal digits")
    try:
        (extract if args.command == "extract" else verify)(args)
    except (OSError, ValueError, KeyError, TypeError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f"BLOCKED: {exc}\n")


if __name__ == "__main__":
    main()
