#!/usr/bin/env python3
"""Inspect an offline primary GPT image with explicit sector size; omit unique GUIDs."""
import argparse
import json
from pathlib import Path
import struct
import sys
import zlib

CAPACITY = {"boot": 40960 * 1024, "recovery": 41472 * 1024}


def parse(path, sector):
    if sector not in (512, 4096):
        raise ValueError("sector size must be 512 or 4096")
    if path.is_symlink() or not path.is_file():
        raise ValueError("expected local regular file")
    size = path.stat().st_size
    with path.open("rb") as fp:
        fp.seek(sector)
        header = fp.read(sector)
        if len(header) != sector or header[:8] != b"EFI PART":
            raise ValueError("primary GPT not at LBA 1")
        revision, hsize, hcrc, reserved, current, backup, first, last = \
            struct.unpack_from("<IIIIQQQQ", header, 8)
        if revision != 0x10000 or not 92 <= hsize <= sector or reserved or current != 1:
            raise ValueError("unsupported or malformed GPT header")
        if not current < first <= last < backup:
            raise ValueError("invalid usable LBA range")
        check = bytearray(header[:hsize])
        check[16:20] = b"\0" * 4
        if zlib.crc32(check) != hcrc:
            raise ValueError("GPT header CRC mismatch")
        start, count, width, crc = struct.unpack_from("<QIII", header, 72)
        length = count * width
        if not count or width < 128 or width % 128 or length > 16 * 1024 * 1024:
            raise ValueError("unsupported GPT entry geometry")
        if start < 2 or start * sector + length > min(size, first * sector):
            raise ValueError("GPT entries out of bounds")
        fp.seek(start * sector)
        entries = fp.read(length)
        if len(entries) != length or zlib.crc32(entries) != crc:
            raise ValueError("GPT entry CRC mismatch")
    rows = []
    names = set()
    for off in range(0, length, width):
        entry = entries[off:off + width]
        if not any(entry[:16]):
            continue
        lo, hi = struct.unpack_from("<QQ", entry, 32)
        name = entry[56:128].decode("utf-16-le").rstrip("\0")
        if not name or name in names or "\0" in name or not first <= lo <= hi <= last:
            raise ValueError("invalid or duplicate GPT entry")
        names.add(name)
        rows.append({"name": name, "start_lba": lo, "end_lba": hi,
                     "bytes": (hi - lo + 1) * sector})
    ordered = sorted(rows, key=lambda x: x["start_lba"])
    if any(a["end_lba"] >= b["start_lba"] for a, b in zip(ordered, ordered[1:])):
        raise ValueError("overlapping GPT partitions")
    return {"sector_bytes": sector, "primary_crc": "MATCH", "partitions": ordered,
            "backup_gpt": "NOT_VERIFIED", "device_match": "NOT_VERIFIED"}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("image", type=Path)
    p.add_argument("--sector-size", type=int, required=True, choices=[512, 4096])
    p.add_argument("--compare-x800l", action="store_true")
    a = p.parse_args(argv)
    try:
        report = parse(a.image, a.sector_size)
        if a.compare_x800l:
            report["observed_size_comparison"] = {
                row["name"]: "MATCH" if row["bytes"] == CAPACITY[row["name"]] else "MISMATCH"
                for row in report["partitions"] if row["name"] in CAPACITY}
        print(json.dumps(report, indent=2, sort_keys=True))
        return 2 if "MISMATCH" in report.get("observed_size_comparison", {}).values() else 0
    except (OSError, ValueError, struct.error) as exc:
        print(f"BLOCKED: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
