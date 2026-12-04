#!/usr/bin/env python3
"""Inventory extracted boot-chain images; no device operations or signature verdict."""
import argparse
import hashlib
import json
import re
from pathlib import Path
import struct
import sys

# Device observations, not guessed write limits for other models.
CAPACITY = {"boot": 40960 * 1024, "recovery": 41472 * 1024}
# S3 X800L10h only; do not extend these to X800L20j without evidence.
S3_CAPACITY = {"laf": 48 * 1024**2, "lafbak": 48 * 1024**2,
               "aboot": 2 * 1024**2, "abootbak": 2 * 1024**2,
               "xbl": 3 * 1024**2, "xblbak": 3 * 1024**2,
               "xbl2": 3 * 1024**2, "xbl2bak": 3 * 1024**2,
               "recoverybak": 41472 * 1024}
PARTITIONS = {"boot", "recovery", "recoverybak", "aboot", "abootbak",
              "laf", "lafbak", "xbl", "xblbak", "xbl2", "xbl2bak",
              "tz", "tzbak", "hyp", "hypbak", "rpm", "rpmbak",
              "pmic", "pmicbak", "devinfo", "sbl1", "sbl1bak"}
FILE = re.compile(r"(?:(\d+)\.)?([A-Za-z0-9_]+)\.(?:img|bin)")
REQUIRED = {"boot", "recovery", "aboot", "laf", "xbl"}


def align(n, page):
    return (n + page - 1) // page * page


def boot_header(header, size):
    if len(header) < 608:
        raise ValueError("truncated Android boot header")
    fields = struct.unpack_from("<10I", header, 8)
    kernel, _, ramdisk, _, second, _, _, page, word40, os_word = fields
    if page not in (2048, 4096, 8192, 16384, 32768, 65536):
        raise ValueError("unsupported legacy page size (modern header or malformed)")
    if size < page or kernel == 0:
        raise ValueError("missing legacy boot header page or kernel")
    sections = {}
    cursor = page
    for name, length in (("kernel", kernel), ("ramdisk", ramdisk), ("second", second)):
        if cursor + length > size:
            raise ValueError(f"truncated {name}")
        sections[name] = {"offset": cursor, "bytes": length}
        cursor += align(length, page)
    if cursor > size:
        raise ValueError("truncated aligned legacy payload")
    # Legacy Qualcomm trees may interpret offset 40 as dt_size rather than header_version.
    # Do not choose a meaning from Android version or integer alone.
    return {"format": "ANDROID_LEGACY_CANDIDATE", "page_size": page,
            "word_at_40": word40, "word_at_44": os_word, "sections": sections,
            "aligned_payload_min_bytes": cursor, "unclassified_tail_bytes": size - cursor,
            "header_variant": "UNRESOLVED",
            "signature": "NOT_VERIFIED"}


def elf_header(header, size):
    if len(header) < 16 or header[4] not in (1, 2) or header[5] not in (1, 2):
        raise ValueError("invalid ELF identification")
    bits = 32 if header[4] == 1 else 64
    endian = "<" if header[5] == 1 else ">"
    fmt = endian + ("HHIIIIIHHHHHH" if bits == 32 else "HHIQQQIHHHHHH")
    if len(header) < 16 + struct.calcsize(fmt):
        raise ValueError("truncated ELF header")
    _, machine, _, entry, phoff, _, _, ehsize, phentsize, phnum, _, _, _ = \
        struct.unpack_from(fmt, header, 16)
    if ehsize != 16 + struct.calcsize(fmt) or ehsize > size:
        raise ValueError("invalid ELF header size")
    expected = 32 if bits == 32 else 56
    if phnum == 65535 or (phnum and (phoff < ehsize or phentsize != expected
                                      or phoff + phentsize * phnum > size)):
        raise ValueError("invalid or unsupported ELF program header table")
    return {"format": "ELF", "bits": bits, "machine": machine,
            "entry": entry, "program_headers": phnum,
            "program_header_table_offset": phoff, "signature": "NOT_VERIFIED"}


def image(path, partition, target, build=None):
    if path.is_symlink() or not path.is_file():
        raise ValueError("image must be a regular local file")
    size = path.stat().st_size
    sha = hashlib.sha256()
    with path.open("rb") as fp:
        header = fp.read(65536)
        sha.update(header)
        for block in iter(lambda: fp.read(1024 * 1024), b""):
            sha.update(block)
        if size >= 64:
            fp.seek(-64, 2)
            footer = fp.read(64)
        else:
            footer = b""
        if size == 0:
            raise ValueError("empty image")
        if header.startswith(b"ANDROID!"):
            detail = boot_header(header, size)
        elif header.startswith(b"\x7fELF"):
            detail = elf_header(header, size)
            fmt = "<" if header[5] == 1 else ">"
            bits = detail["bits"]
            fp.seek(detail["program_header_table_offset"])
            for _ in range(detail["program_headers"]):
                values = struct.unpack(fmt + ("8I" if bits == 32 else "II6Q"),
                                       fp.read(32 if bits == 32 else 56))
                offset, length = (values[1], values[4]) if bits == 32 else (values[2], values[5])
                if length and offset + length > size:
                    raise ValueError("ELF segment outside image")
        elif header.startswith(b"\x3a\xff\x26\xed"):
            raise ValueError("Android sparse image: reconstruct raw image first")
        else:
            detail = {"format": "UNKNOWN_RAW_OR_VENDOR", "signature": "NOT_VERIFIED"}
    capacity = CAPACITY.get(partition) if target == "X800L" else None
    if target == "X800L" and build == "X800L10h":
        capacity = S3_CAPACITY.get(partition, capacity)
    detail.update({"bytes": size, "sha256": sha.hexdigest(),
                   "capacity_bytes": capacity,
                   "capacity_status": ("UNKNOWN" if capacity is None else
                                       "FITS" if size <= capacity else "EXCEEDS"),
                   "avb_footer_magic": footer.startswith(b"AVBf"),
                   "install_authorized": False,
                   "status": "STATIC_VERIFIED" if detail["format"] != "UNKNOWN_RAW_OR_VENDOR"
                   else "BLOCKED"})
    if detail["capacity_status"] == "EXCEEDS":
        detail["status"] = "BLOCKED"
    if partition in ("boot", "recovery", "recoverybak") and detail["format"] != "ANDROID_LEGACY_CANDIDATE":
        detail["status"] = "BLOCKED"
    return detail


def inventory(directory, target, build):
    if not directory.is_dir() or directory.is_symlink():
        raise ValueError("expected local extraction directory")
    rows = {}
    for path in sorted(directory.iterdir()):
        match = FILE.fullmatch(path.name)
        if not match or match[2] not in PARTITIONS:
            continue
        lun, part = match.groups()
        key = f"{lun if lun is not None else 'unknown'}.{part}"
        if key in rows:
            raise ValueError(f"duplicate image mapping: {key}")
        try:
            rows[key] = image(path, part, target, build)
        except (ValueError, OSError, struct.error) as exc:
            rows[key] = {"status": "BLOCKED", "error": str(exc)}
    present = {key.split(".", 1)[1] for key in rows}
    missing = sorted(REQUIRED - present)
    return {"target_label": target, "build_label": build,
            "identity_verified": False, "images": rows, "missing": missing,
            "status": "BLOCKED" if missing or any(x["status"] == "BLOCKED" for x in rows.values())
            else "STATIC_VERIFIED", "boot_authorized": False}


def compare(left, right):
    result = {}
    for key in sorted(left["images"].keys() | right["images"].keys()):
        a, b = left["images"].get(key), right["images"].get(key)
        if a is None or b is None:
            status = "MISSING"
        elif not a.get("sha256") or not b.get("sha256"):
            status = "BLOCKED"
        else:
            status = "IDENTICAL" if a["sha256"] == b["sha256"] else "DIFFERENT"
        result[key] = {"result": status, "left": a, "right": b}
    return {"left": [left["target_label"], left["build_label"]],
            "right": [right["target_label"], right["build_label"]],
            "comparison": result, "interchangeability": "NOT_ESTABLISHED"}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    commands = p.add_subparsers(dest="command", required=True)
    scan = commands.add_parser("inventory")
    scan.add_argument("directory", type=Path)
    scan.add_argument("--model", required=True, choices=["X800L", "X800K", "H970", "L01J", "V20", "G5", "G6"])
    scan.add_argument("--build", required=True)
    diff = commands.add_parser("compare")
    diff.add_argument("left", type=Path)
    diff.add_argument("right", type=Path)
    args = p.parse_args(argv)
    try:
        if args.command == "inventory":
            report = inventory(args.directory, args.model, args.build)
        else:
            report = compare(json.loads(args.left.read_text()), json.loads(args.right.read_text()))
        print(json.dumps(report, indent=2, sort_keys=True))
        return 2 if report.get("status") == "BLOCKED" else 0
    except (ValueError, OSError, KeyError, TypeError, struct.error) as exc:
        print(f"BLOCKED: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
