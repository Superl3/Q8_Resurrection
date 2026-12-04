#!/usr/bin/env python3
"""Offline static validation, never a compilation or device claim."""
import argparse
import ast
import json
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SHA = re.compile(r"[0-9a-f]{40}")
DENY = {".kdz", ".dz", ".img", ".bin", ".mbn", ".elf", ".so", ".zip",
        ".log", ".pem", ".key", ".apk", ".odex", ".oat", ".vdex", ".dtb", ".dtbo", ".acdb"}
PRIVATE = {"raw_logs", "vendor-blobs", "firmware", "evidence", "out", "private", "verified", "extracted", "system-tree"}
CONTRACT = {"docs/INTERFACE_CONTRACT.md", "docs/SOURCE_LOCK.md",
            "docs/HARDWARE_MATRIX.md", "docs/TEST_MATRIX.md"}

def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args])

def tracked():
    return [p.decode() for p in git("ls-files", "-z").split(b"\0") if p]

def changed(base):
    if not base or not SHA.fullmatch(base) or base == "0" * 40:
        return tracked()
    try:
        return [p.decode() for p in git("diff", "--name-only", "--diff-filter=ACMRT",
                   "-z", base, "HEAD").split(b"\0") if p]
    except subprocess.CalledProcessError:
        return tracked()

def validate_candidates(path):
    data = json.loads(path.read_text())
    if data["schema"] != 1 or data["status"] != "BLOCKED" or not data["unresolved"]:
        raise ValueError("candidate inventory must not masquerade as approved lock")
    ids = set()
    for s in data["sources"]:
        if (not SHA.fullmatch(s["sha"]) or not s["url"].startswith("https://github.com/")
                or not s["branch"] or not s["license"] or not s["compatibility"]
                or s["id"] in ids):
            raise ValueError("invalid candidate source")
        ids.add(s["id"])
    if not ids:
        raise ValueError("empty candidate inventory")

def validate_manifest(path):
    root = ET.parse(path).getroot()
    if root.tag != "manifest":
        raise ValueError("not a repo manifest")
    if any(root.findall(t) for t in ("include", "submanifest", "extend-project", "remove-project")):
        raise ValueError("manifest must be flattened")
    if len(list(root.iter("project"))) != len(root.findall("project")):
        raise ValueError("nested projects unsupported")
    result = {}
    for p in root.findall("project"):
        name = p.get("name", "")
        dest = p.get("path", name)
        rev = p.get("revision", "")
        if not name or not dest or Path(dest).is_absolute() or ".." in Path(dest).parts or dest in result or not SHA.fullmatch(rev):
            raise ValueError("invalid/duplicate path or floating project revision: " + dest)
        result[dest] = (name, rev)
    if not result:
        raise ValueError("empty manifest")
    return result

def regions(paths):
    result = set()
    for p in paths:
        if p in CONTRACT or p.startswith(("manifests/", "tools/build/", ".github/")):
            result.update(("kernel", "device", "audio", "integration"))
        if p.startswith(("kernel/", "reports/kernel/")) or p.endswith((".dts", ".dtsi", "defconfig")):
            result.add("kernel")
        if p.startswith(("device/", "vendor/", "reports/device-tree/")):
            result.add("device")
        if p.startswith(("hardware/", "audio/", "reports/audio/")) or any(x in p.lower() for x in ("dac", "audio", "mixer")):
            result.add("audio")
        if p.startswith(("tools/diagnostics/", "tools/test/", "tests/")):
            result.add("diagnostics")
    return sorted(result)

def private_reasons(path, prefix):
    parts = Path(path).parts
    # Allow only reviewed public analysis tools and curated firmware metadata.
    public_firmware = (
        len(parts) == 3 and parts[:2] == ("tools", "firmware")
        and Path(path).suffix.lower() in {".py", ".md"}
    ) or (
        parts[:2] == ("reports", "firmware")
        and (len(parts) == 3 and Path(path).suffix.lower() == ".md"
             or len(parts) == 4 and re.fullmatch(r"X800L\d{2}[a-z]", parts[2])
             and parts[3] in {"inventory.json", "SHA256SUMS"})
    )
    # Exact S4 public report paths reviewed in PR #10. Do not allow
    # arbitrary JSON, additional firmware versions or binary signatures.
    public_firmware = public_firmware or path in {
        "reports/firmware/X800L20a/" + name for name in (
            "REPORT_SHA256SUMS", "audio-diff.json", "boot-diff.json",
            "file-diff.json", "stock20j-and-ramdisk.json",
            "upstream-compatibility.json", "verification.json"
        )
    }
    restricted = set(parts) & PRIVATE
    if public_firmware:
        restricted.discard("firmware")
    return (bool(restricted) or Path(path).suffix.lower() in DENY
            or Path(path).name in {".env", "manifest.private.json"}
            or prefix.startswith((b"\x7fELF", b"ANDROID!", b"PK\x03\x04", b"\xd0\x0d\xfe\xed", b"\x3a\xff\x26\xed"))
            or b"version https://git-lfs.github.com/spec/v1" in prefix)

def run(base):
    errors, blocked = [], []
    paths = tracked()
    edits = changed(base)
    for p in paths:
        path = ROOT / p
        if not path.is_file() or path.is_symlink():
            errors.append("unavailable or symlink: " + p)
            continue
        with path.open("rb") as stream:
            if private_reasons(p, stream.read(512)):
                errors.append("restricted path/content: " + p)
    for p in edits:
        path = ROOT / p
        if not path.is_file() or path.is_symlink():
            continue
        try:
            if path.suffix == ".py":
                ast.parse(path.read_text(), filename=p)
            elif path.suffix == ".sh":
                subprocess.run(["bash", "-n", str(path)], check=True)
            elif path.suffix == ".xml":
                ET.parse(path)
                if p.startswith("manifests/") and not p.startswith("manifests/local/"):
                    validate_manifest(path)
            elif path.suffix == ".json":
                json.loads(path.read_text())
            elif path.suffix in (".dts", ".dtsi"):
                src = path.read_text()
                if path.suffix == ".dtsi" or re.search(r"(?m)^\s*#\s*include|/include/", src):
                    blocked.append("DTS needs kernel include context: " + p)
                else:
                    subprocess.run(["dtc", "-I", "dts", "-O", "dtb", "-o", "/dev/null", str(path)], check=True)
        except (ValueError, SyntaxError, ET.ParseError, OSError, subprocess.CalledProcessError) as exc:
            errors.append(p + ": " + str(exc))
    try:
        validate_candidates(ROOT / "manifests/upstream-candidates.json")
        subprocess.run([sys.executable, str(ROOT / "tests/check_structure.py")], check=True)
    except (ValueError, KeyError, OSError, subprocess.CalledProcessError) as exc:
        errors.append(str(exc))
    interfaces = sorted(set(edits) & CONTRACT)
    if interfaces:
        blocked.append("M review required for shared contract changes")
    return {"status": "BLOCKED" if errors else "STATIC_VERIFIED",
            "scope": "executed static checks only", "errors": errors,
            "blocked_checks": blocked, "regions": regions(edits),
            "interface_changes": interfaces, "build": "NOT_EXERCISED",
            "device": "NOT_EXERCISED"}

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--base")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = run(args.base)
    body = json.dumps(result, indent=2) + "\n"
    if args.output:
        args.output.write_text(body)
    print(body)
    sys.exit(bool(result["errors"]))
