#!/usr/bin/env python3
"""Inventory/carve uncompressed FDT v17 candidates in bounded offline files.

Reference: Devicetree Specification v0.3, chapter 5.
No board selection, no signature validation, no device access. No compressed
kernel decoding, Qualcomm DT table interpretation or DT overlay application.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import struct
import sys

MAGIC = b"\xd0\x0d\xfe\xed"
MAX_INPUT = 128 * 1024 * 1024
MAX_DTB = 16 * 1024 * 1024
MAX_CANDIDATES = 8192
CODEC = re.compile(r"es9218", re.I)


def cstr(data, start):
    if not 0 <= start < len(data):
        raise ValueError("string offset outside block")
    end = data.find(b"\0", start)
    if end < 0:
        raise ValueError("unterminated string")
    return data[start:end].decode("ascii"), end + 1


def strings(value):
    if not value or value[-1] != 0:
        raise ValueError("invalid string property")
    return value[:-1].decode("ascii").split("\0")


def cells(value):
    if len(value) % 4:
        raise ValueError("invalid cell length")
    return list(struct.unpack(">" + "I" * (len(value) // 4), value))


def parse(data):
    if len(data) < 40:
        raise ValueError("truncated FDT header")
    magic, total, so, st, rsv, ver, compat, _, slen, structlen = struct.unpack_from(">10I", data)
    if magic != 0xd00dfeed or ver != 17 or compat > 17:
        raise ValueError("not supported FDT v17")
    if not 40 <= total <= min(MAX_DTB, len(data)):
        raise ValueError("invalid FDT size")
    if not (40 <= rsv < so <= so + structlen <= st <= st + slen <= total
            and rsv % 8 == 0 and so % 4 == 0 and structlen % 4 == 0):
        raise ValueError("invalid or overlapping FDT blocks")
    # A reservation terminator is mandatory; do not publish memory addresses.
    terminated = False
    for pos in range(rsv, so - 15, 16):
        if struct.unpack_from(">QQ", data, pos) == (0, 0):
            terminated = True
            break
    if not terminated:
        raise ValueError("missing FDT reservation terminator")
    structblock, names = data[so:so + structlen], data[st:st + slen]
    pos, root_seen, ended = 0, False, False
    stack = []
    root = {}
    codec = []
    while pos < len(structblock):
        token = struct.unpack_from(">I", structblock, pos)[0]
        pos += 4
        if token == 1:
            name, end = cstr(structblock, pos)
            pos = (end + 3) & ~3
            if pos > len(structblock) or len(stack) >= 128:
                raise ValueError("invalid FDT node")
            if not stack:
                if root_seen or name:
                    raise ValueError("invalid root")
                root_seen = True
            elif not name or "/" in name:
                raise ValueError("invalid node name")
            stack.append({"name": name, "props": {}, "children": False})
            if len(stack) > 1:
                stack[-2]["children"] = True
        elif token == 2:
            if not stack:
                raise ValueError("unbalanced end node")
            node = stack.pop()
            props = node["props"]
            if not stack:
                root = {k: v for k, v in props.items() if k in ("model", "compatible", "qcom,msm-id", "qcom,board-id")}
            elif CODEC.search(node["name"]) or any(CODEC.search(s) for s in props.get("compatible", [])):
                path = "/" + "/".join(n["name"] for n in stack[1:] + [node])
                parent = stack[-1]["props"]
                reg = props.get("reg")
                # Infer the unit address only when parent explicitly declares one address cell.
                address = reg[0] if reg and parent.get("#address-cells") == [1] else None
                codec.append({"path": path, "compatible": props.get("compatible"),
                              "status": props.get("status"), "reg_cells": reg,
                              "parent_address_cells": parent.get("#address-cells"),
                              "address_0x48_candidate": address == 0x48 if address is not None else None})
        elif token == 3:
            if not stack or stack[-1]["children"] or pos + 8 > len(structblock):
                raise ValueError("misplaced property")
            length, nameoff = struct.unpack_from(">II", structblock, pos)
            pos += 8
            end = pos + length
            if end > len(structblock):
                raise ValueError("property outside structure block")
            key, _ = cstr(names, nameoff)
            value = structblock[pos:end]
            pos = (end + 3) & ~3
            if pos > len(structblock):
                raise ValueError("invalid property padding")
            if key in ("compatible", "model", "status"):
                stack[-1]["props"][key] = strings(value)
            elif key in ("reg", "#address-cells", "qcom,msm-id", "qcom,board-id"):
                stack[-1]["props"][key] = cells(value)
        elif token == 4:
            continue
        elif token == 9:
            if stack or not root_seen or pos != len(structblock):
                raise ValueError("invalid FDT end token")
            ended = True
            break
        else:
            raise ValueError("unknown FDT token")
    if not ended:
        raise ValueError("missing FDT end token")
    return {"bytes": total, "sha256": hashlib.sha256(data[:total]).hexdigest(),
            "root": root, "es9218_nodes": codec, "selection": "NOT_ESTABLISHED",
            "stock_driver_binding": "NOT_INFERRED"}


def scan(data):
    if len(data) > MAX_INPUT:
        raise ValueError("input exceeds bounded scanner limit")
    offset, attempts, rejected = 0, 0, 0
    result = []
    while True:
        at = data.find(MAGIC, offset)
        if at < 0:
            break
        attempts += 1
        if attempts > MAX_CANDIDATES:
            raise ValueError("too many candidate headers")
        offset = at + 4
        try:
            if at + 8 > len(data):
                raise ValueError("truncated candidate")
            total = struct.unpack_from(">I", data, at + 4)[0]
            if not 40 <= total <= min(MAX_DTB, len(data) - at):
                raise ValueError("invalid candidate size")
            info = parse(data[at:at + total])
        except (ValueError, struct.error):
            rejected += 1
            continue
        info["offset"] = at
        result.append(info)
        offset = at + total
    return {"image_sha256": hashlib.sha256(data).hexdigest(),
            "candidates": result, "rejected_magic_hits": rejected,
            "status": "STATIC_VERIFIED" if result else "BLOCKED",
            "scope": "raw FDT v17 candidates only", "selected_dtb": None}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("image", type=Path)
    p.add_argument("--extract-dir", type=Path, help="new local directory only")
    args = p.parse_args(argv)
    try:
        if args.image.is_symlink() or not args.image.is_file():
            raise ValueError("expected regular offline image")
        with args.image.open("rb") as fp:
            data = fp.read(MAX_INPUT + 1)
        report = scan(data)
        if args.extract_dir and report["candidates"]:
            args.extract_dir.mkdir()
            for row in report["candidates"]:
                name = f"{row['offset']:08x}-{row['sha256']}.dtb"
                with (args.extract_dir / name).open("xb") as fp:
                    fp.write(data[row["offset"]:row["offset"] + row["bytes"]])
        print(json.dumps(report, indent=2, sort_keys=True))
        return 0 if report["candidates"] else 2
    except (OSError, ValueError, struct.error) as exc:
        print(f"BLOCKED: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
