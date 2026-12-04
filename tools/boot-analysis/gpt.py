#!/usr/bin/env python3
"""Inspect offline primary and optional backup GPT images; omit unique GUIDs."""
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


def verify_pair(primary, backup, sector):
    """Check a compact extracted backup GPT against a validated primary.

    The backup header must be the last sector in the extracted backup image.
    Its original LBA is read from the primary; padding after the header is not
    guessed away. Neither file is a whole-device disk image.
    """
    primary_result = parse(primary, sector)
    if backup.is_symlink() or not backup.is_file():
        raise ValueError("expected regular backup GPT image")
    size = backup.stat().st_size
    if size < 2 * sector or size % sector:
        raise ValueError("invalid backup GPT image length")
    with primary.open("rb") as fp:
        fp.seek(sector)
        ph = fp.read(sector)
        _, secondary_lba, first, last = struct.unpack_from("<QQQQ", ph, 24)
        entry_lba, count, width, crc = struct.unpack_from("<QIII", ph, 72)
        fp.seek(entry_lba * sector)
        entries = fp.read(count * width)
    origin = secondary_lba + 1 - size // sector
    if origin <= last:
        raise ValueError("backup image origin overlaps usable sectors")
    with backup.open("rb") as fp:
        fp.seek(-sector, 2)
        bh = fp.read(sector)
        if bh[:8] != b"EFI PART":
            raise ValueError("backup GPT header not at last sector")
        rev, hsize, hcrc, reserved = struct.unpack_from("<IIII", bh, 8)
        current, alternate, bf, bl = struct.unpack_from("<QQQQ", bh, 24)
        belba, bcount, bwidth, bcrc = struct.unpack_from("<QIII", bh, 72)
        if (rev != 0x10000 or not 92 <= hsize <= sector or reserved
                or (current, alternate, bf, bl) != (secondary_lba, 1, first, last)
                or bh[56:72] != ph[56:72]
                or (bcount, bwidth, bcrc) != (count, width, crc)):
            raise ValueError("backup GPT header does not match primary")
        check = bytearray(bh[:hsize])
        check[16:20] = b"\0" * 4
        if zlib.crc32(check) != hcrc:
            raise ValueError("backup GPT header CRC mismatch")
        if belba < origin or (belba - origin) * sector + count * width > size - sector:
            raise ValueError("backup GPT entries out of bounds")
        fp.seek((belba - origin) * sector)
        be = fp.read(count * width)
        if be != entries or zlib.crc32(be) != crc:
            raise ValueError("backup GPT entries differ")
    primary_result["backup_gpt"] = "MATCH"
    return primary_result


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("image", type=Path)
    p.add_argument("--sector-size", type=int, required=True, choices=[512, 4096])
    p.add_argument("--compare-x800l", action="store_true")
    p.add_argument("--backup-image", type=Path)
    a = p.parse_args(argv)
    try:
        report = (verify_pair(a.image, a.backup_image, a.sector_size)
                  if a.backup_image else parse(a.image, a.sector_size))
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
