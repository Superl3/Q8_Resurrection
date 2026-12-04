#!/usr/bin/env python3
"""Recheck exact X800L10h S3 evidence using actual immutable local files.

Outputs metadata/hashes only, no device I/O, image rewriting or signing.
A matching byte range is not an installable image.
"""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import sys

import gpt
import inspect_images
import scan_dtb
import boot_signature

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "firmware"))
import kdz

KDZ_SHA = "d395e95028df9dd01216e7b64544a6b86fd7edb0d38e4a6a2204801911e0a4b1"
NAMES = ("4.boot", "4.recovery", "0.laf", "0.lafbak", "4.recoverybak",
         "4.aboot", "4.abootbak", "1.xbl", "1.xblbak", "2.xbl2", "2.xbl2bak")
PAIRS = (("4.recovery", "4.recoverybak"), ("0.laf", "0.lafbak"),
         ("4.aboot", "4.abootbak"), ("1.xbl", "1.xblbak"),
         ("2.xbl2", "2.xbl2bak"), ("1.xbl", "2.xbl2"))
ROOT = Path(__file__).resolve().parents[2]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def range_hash(fp, offset, length):
    digest = hashlib.sha256()
    fp.seek(offset)
    while length:
        block = fp.read(min(1024**2, length))
        require(bool(block), "truncated range")
        digest.update(block)
        length -= len(block)
    return digest.hexdigest()


def der_sequence_extent(data):
    """Only a bounded top-level DER SEQUENCE length, not a signature parser."""
    if len(data) < 2 or data[0] != 0x30:
        return None
    length, header = data[1], 2
    if length & 0x80:
        n = length & 0x7f
        if not 1 <= n <= 4 or len(data) < 2 + n or data[2] == 0:
            return None
        length, header = int.from_bytes(data[2:2+n], "big"), 2+n
        if length < 128:
            return None
    return header + length if header + length <= len(data) else None


def android_details(data, capacity, expected_sections, expected_dtbs, target, require_crypto=False):
    info = inspect_images.boot_header(data[:65536], capacity)
    fields = struct.unpack_from("<10I", data, 8)
    page = fields[7]
    require(page == 4096 and fields[4] == 0 and fields[8] == 0,
            "unexpected S3 legacy header")
    detail = {}
    for key in ("kernel", "ramdisk"):
        row = info["sections"][key]
        part = data[row["offset"]:row["offset"]+row["bytes"]]
        require({"bytes": len(part), "sha256": sha(part)} == expected_sections[key],
                f"{key} section differs from S3 inventory")
        detail[key] = dict(row, sha256=sha(part))
        if key == "kernel":
            require(part.startswith(b"\x02\x21\x4c\x18"), "unexpected kernel encoding")
            candidates = scan_dtb.scan(part)["candidates"]
            require(len(candidates) == len(expected_dtbs) and
                    {x["sha256"] for x in candidates} == expected_dtbs,
                    "kernel DTB candidates differ")
        else:
            require(part.startswith(b"\x1f\x8b"), "unexpected ramdisk encoding")
    end = info["aligned_payload_min_bytes"]
    tail = data[end:capacity]
    # Do not transform or emit trimmed bytes. This is only a length observation.
    tail_span = len(tail.rstrip(b"\0"))
    require(tail_span > 0, "expected nonzero S3 trailing bytes absent")
    signature = boot_signature.inspect(data, end, capacity, target)
    require(signature["embedded_key_verification"] != "INVALID", "embedded signature mismatch")
    if require_crypto:
        require(signature["embedded_key_verification"] == "VALID", "embedded signature not verified")
    return {"format": info["format"], "page_size": page,
            "header_variant": "LEGACY_LAYOUT_CANDIDATE",
            "kernel_addr": fields[1], "ramdisk_addr": fields[3],
            "second_addr": fields[5], "tags_addr": fields[6],
            "word_at_40": fields[8], "word_at_44": fields[9],
            "second_bytes": fields[4], "sections": detail,
            "kernel_encoding": "LZ4_LEGACY_MAGIC", "ramdisk_encoding": "GZIP_MAGIC",
            "dtb_candidates_inside_kernel": len(candidates), "selected_dtb": None,
            "aligned_payload_end": end, "nonzero_tail_span": tail_span,
            "nonzero_tail_sha256": sha(tail[:tail_span]),
            "tail_der_sequence_extent": der_sequence_extent(tail[:tail_span]),
            "tail_interpretation": "AVB1_STRUCTURE_NOT_OEM_VERIFIED",
            "boot_signature": signature,
            "avb_footer_magic_at_gpt_end": data[capacity-64:capacity-60] == b"AVBf"}


def elf_details(data, capacity):
    info = inspect_images.elf_header(data[:65536], capacity)
    endian = "<" if data[5] == 1 else ">"
    bits = info["bits"]
    width = 32 if bits == 32 else 56
    for n in range(info["program_headers"]):
        off = info["program_header_table_offset"] + n * width
        row = struct.unpack_from(endian + ("8I" if bits == 32 else "II6Q"), data, off)
        start, count = (row[1], row[4]) if bits == 32 else (row[2], row[5])
        require(not count or start + count <= capacity, "ELF segment exceeds GPT capacity")
    return info


def verify(kdz_path, extracted, inventory, require_crypto=False):
    meta = inventory["metadata"]
    require(meta["model"] == "LGM-X800L" and meta["build"] == "X800L10h"
            and meta["kdz_sha256"] == KDZ_SHA, "not pinned S3 identity")
    with kdz.open_regular(kdz_path) as fp:
        container = kdz.inspect(fp)
        require(container["format"] == "KDZ_V3" and container["bytes"] == meta["kdz_bytes"]
                and container["sha256"] == KDZ_SHA and container["md5"] == meta["kdz_md5"],
                "KDZ format/identity mismatch")
        dz = container["dz"]
        container["dz_sha256"] = range_hash(fp, dz["offset"], dz["bytes"])
        require(container["dz_sha256"] == meta["dz_sha256"], "DZ hash mismatch")
    rows = {x["file"]: x for x in inventory["images"]}
    require(len(rows) == len(inventory["images"]) == 51, "unexpected image inventory")
    all_gpt = {}
    caps = {}
    for lun in range(7):
        primary, backup = [extracted / f"{lun}.{p}GPT.img" for p in ("Primary", "Backup")]
        for path in (primary, backup):
            require(not path.is_symlink() and path.is_file(), "missing GPT image")
            require(path.stat().st_size == rows[path.name]["bytes"]
                    and sha(path.read_bytes()) == rows[path.name]["sha256"],
                    "GPT image hash mismatch: " + path.name)
        result = gpt.verify_pair(primary, backup, 4096)
        expected = [{k: x[k] for k in ("name", "start_lba", "end_lba", "bytes")}
                    for x in inventory["gpts"][str(lun)]["partitions"]]
        require(result["partitions"] == expected, "GPT entries differ from S3")
        caps.update({(lun, x["name"]): x["bytes"] for x in result["partitions"]})
        all_gpt[str(lun)] = result
    require(len(caps) == 68, "unexpected GPT entry count")
    sections = {x["image"]: x["sections"] for x in inventory["boot_sections"]}
    for name, original in (("0.lafbak", "0.laf"), ("4.recoverybak", "4.recovery")):
        sections[name] = sections[original]
    expected_dtbs = {x["sha256"] for x in inventory["dtb_candidates"]}
    require(len(expected_dtbs) == 8, "unexpected DTB count")
    reports = {}
    for name in NAMES:
        path = extracted / (name + ".img")
        require(not path.is_symlink() and path.is_file(), "missing image: " + name)
        row = rows[path.name]
        require(path.stat().st_size == row["bytes"] <= scan_dtb.MAX_INPUT, "image size mismatch")
        data = path.read_bytes()
        require(sha(data) == row["sha256"], "image hash mismatch: " + name)
        lun, part = name.split(".", 1)
        cap = caps[int(lun), part]
        require(cap == row["gpt_capacity"] and len(data) >= cap, "capacity mismatch")
        extra = data[cap:]
        require(not any(extra), "nonzero bytes beyond GPT capacity")
        detail = (android_details(data, cap, sections[name], expected_dtbs,
                                      "/" + part.removesuffix("bak"), require_crypto)
                  if name in sections else elf_details(data, cap))
        reports[name] = dict(detail, file_bytes=len(data), gpt_capacity_bytes=cap,
                             sha256=row["sha256"], gpt_range_sha256=sha(data[:cap]),
                             zero_excess_bytes=len(extra), install_authorized=False)
    comparisons = []
    for a, b in PAIRS:
        same = reports[a]["gpt_range_sha256"] == reports[b]["gpt_range_sha256"]
        require(same, "S3 GPT-range pair differs: " + a + "/" + b)
        comparisons.append({"left": a, "right": b, "gpt_range_sha256_match": same,
                            "whole_file_sha256_match": reports[a]["sha256"] == reports[b]["sha256"]})
    return {"status": "STATIC_VERIFIED", "scope": "X800L10h local bytes, not X800L20j",
            "kdz": container, "gpt_pairs": all_gpt, "gpt_entries": len(caps),
            "images": reports, "comparisons": comparisons,
            "oem_signature": "NOT_VERIFIED", "hardware_rollback": "UNKNOWN",
            "unlock": "BLOCKED", "recovery": "BLOCKED", "install_authorized": False}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("kdz_path", type=Path)
    p.add_argument("extracted", type=Path)
    p.add_argument("--inventory", type=Path, default=ROOT / "reports/firmware/X800L10h/inventory.json")
    p.add_argument("--require-embedded-signatures", action="store_true",
                   help="require cryptography and valid embedded-key signatures; not OEM trust")
    args = p.parse_args(argv)
    try:
        inventory = json.loads(args.inventory.read_text(encoding="utf-8-sig"))
        result = verify(args.kdz_path, args.extracted, inventory, args.require_embedded_signatures)
        print(json.dumps(result, sort_keys=True, indent=2))
        return 0
    except (ValueError, OSError, KeyError, TypeError, struct.error) as exc:
        print("BLOCKED: " + str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
