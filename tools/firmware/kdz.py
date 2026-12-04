#!/usr/bin/env python3
"""Read-only KDZ V1/V2/V3 container inventory and embedded DZ extraction.

No device access, no repacking, no signature/authenticity claim.
The header layout is documented in nuloperrito/KDZTool, pinned in FIRMWARE_MATRIX.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import struct
import sys

CATALOG = {
    "X800L10h_00_0202.kdz": "c926dececa7b507a979eedaac084c7a5",
    "X800L20j_00_0426.kdz": "a9f1cd16444bf6851111603daf442c3b",
}
FORMATS = {
    (1304, 0x50447932): (1, "<256sII", (8, 272)),
    (1320, 0x80253134): (2, "<256sQQ", (8, 280, 553, 825)),
    (1320, 0x25223824): (3, "<256sQQ", (8, 280, 553, 825)),
}


def open_regular(path):
    path = Path(path)
    if path.is_symlink() or not path.is_file():
        raise ValueError("expected local regular file, not symlink/device")
    fp = path.open("rb")
    if not stat.S_ISREG(os.fstat(fp.fileno()).st_mode):
        fp.close()
        raise ValueError("not a regular file")
    return fp


def digest(fp):
    sha = hashlib.sha256()
    md5 = hashlib.md5(usedforsecurity=False)
    fp.seek(0)
    for block in iter(lambda: fp.read(1024 * 1024), b""):
        sha.update(block)
        md5.update(block)
    return sha.hexdigest(), md5.hexdigest()


def inspect(fp):
    size = os.fstat(fp.fileno()).st_size
    fp.seek(0)
    prefix = fp.read(8)
    if len(prefix) != 8:
        raise ValueError("truncated KDZ prefix")
    key = struct.unpack("<II", prefix)
    if key not in FORMATS:
        raise ValueError("unsupported KDZ header/version; use pinned external extractor")
    version, fmt, offsets = FORMATS[key]
    fp.seek(0)
    header = fp.read(key[0])
    if len(header) != key[0]:
        raise ValueError("truncated KDZ header")
    if version in (2, 3) and header[552] not in (0, 3):
        raise ValueError("unsupported V2/V3 marker")
    records = []
    for off in offsets:
        raw, length, start = struct.unpack_from(fmt, header, off)
        if not any(raw) and not length and not start:
            continue
        name = raw.split(b"\0", 1)[0].decode("ascii", errors="strict")
        if not name or length <= 0 or start < key[0] or start + length > size:
            raise ValueError("invalid KDZ record name or range")
        records.append({"name": name, "offset": start, "bytes": length})
    if len({r["name"] for r in records}) != len(records):
        raise ValueError("duplicate KDZ record name")
    extension = None
    ranges = list(records)
    if version == 3:
        # Fixed extended-memory offset and map offsets from pinned KDZTool.
        ext_size = struct.unpack_from("<I", header, 1097)[0]
        extra_size = struct.unpack_from("<Q", header, 1106)[0]
        extension = {"extended_mem_id_bytes": ext_size,
                     "additional_records_size_raw": extra_size, "maps": [],
                     "secure_partition": "NOT_PARSED",
                     "extension_content": "NOT_INTERPRETED"}
        for name, start, length in [
            ("extended_mem_id", 0x14738, ext_size),
            *[(name, *struct.unpack_from("<QI", header, off))
              for name, off in (("suffix_map", 1114), ("sku_map", 1126),
                                ("extended_sku_map", 1170))]]:
            if not length:
                continue
            if start < key[0] or start + length > size:
                raise ValueError("V3 extension range out of bounds: " + name)
            item = {"name": name, "offset": start, "bytes": length}
            extension["maps"].append(item)
            ranges.append(item)
        if extra_size > size:
            raise ValueError("V3 additional records size out of bounds")
    ordered = sorted(ranges, key=lambda item: item["offset"])
    for a, b in zip(ordered, ordered[1:]):
        if a["offset"] + a["bytes"] > b["offset"]:
            raise ValueError("overlapping KDZ records")
    dz = [item for item in records if item["name"].lower().endswith(".dz")]
    if len(dz) != 1:
        raise ValueError("expected exactly one DZ record")
    sha, md5 = digest(fp)
    return {"format": f"KDZ_V{version}", "bytes": size, "sha256": sha,
            "md5": md5, "records": records, "dz": dz[0],
            "v3_extension": extension, "authenticity": "NOT_VERIFIED"}


def extract_dz(fp, record, output):
    # Explicit destination only; the embedded name never becomes a path.
    remaining = record["bytes"]
    fp.seek(record["offset"])
    created = False
    sha = hashlib.sha256()
    try:
        with Path(output).open("xb") as out:
            created = True
            while remaining:
                block = fp.read(min(remaining, 1024 * 1024))
                if not block:
                    raise ValueError("truncated DZ record during extraction")
                out.write(block)
                sha.update(block)
                remaining -= len(block)
    except BaseException:
        if created:
            Path(output).unlink(missing_ok=True)
        raise
    return {"bytes": record["bytes"], "sha256": sha.hexdigest()}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kdz", type=Path)
    parser.add_argument("--expected-sha256")
    parser.add_argument("--catalog", choices=sorted(CATALOG),
                        help="compare against published 32-hex mirror hash (treated as MD5)")
    parser.add_argument("--extract-dz", type=Path, metavar="NEW_FILE")
    args = parser.parse_args(argv)
    try:
        with open_regular(args.kdz) as fp:
            report = inspect(fp)
            if args.expected_sha256 and report["sha256"] != args.expected_sha256.lower():
                raise ValueError("SHA-256 mismatch")
            if args.catalog:
                if args.kdz.name != args.catalog or report["md5"] != CATALOG[args.catalog]:
                    raise ValueError("catalog filename/hash mismatch")
                report["catalog_match"] = args.catalog
            if args.extract_dz:
                if not args.expected_sha256:
                    raise ValueError("extraction requires an independently recorded SHA-256")
                report["extracted_dz"] = extract_dz(fp, report["dz"], args.extract_dz)
            print(json.dumps(report, indent=2, sort_keys=True))
        return 0
    except (OSError, ValueError, struct.error) as exc:
        print(f"BLOCKED: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
