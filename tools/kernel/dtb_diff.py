#!/usr/bin/env python3
"""Offline FDT v17 inventory, scan, and raw property diff. No device access."""
import argparse
import hashlib
import json
import struct
import subprocess
import tempfile
from pathlib import Path

MAGIC = b"\xd0\x0d\xfe\xed"
HEADER = struct.Struct(">10I")
U32 = struct.Struct(">I")

def digest(data):
    return hashlib.sha256(data).hexdigest()

def parse(data):
    if len(data) < HEADER.size:
        raise ValueError("short FDT header")
    magic, total, st, strings, reserve, version, compat, cpu, ns, nt = HEADER.unpack_from(data)
    if magic != 0xd00dfeed or version != 17 or compat > 17:
        raise ValueError("not supported FDT v17")
    if not (HEADER.size <= total <= len(data)):
        raise ValueError("invalid FDT size")
    if st % 4 or reserve % 8 or any(x < HEADER.size for x in (st, strings, reserve)):
        raise ValueError("invalid FDT block offset")
    if st + nt > total or strings + ns > total or reserve + 16 > total:
        raise ValueError("FDT block exceeds total size")
    if st < strings + ns and strings < st + nt:
        raise ValueError("overlapping FDT blocks")
    # Check memory reservation terminator and overlap with other blocks.
    r = reserve
    while True:
        if r + 16 > total or (r < st + nt and st < r + 16) or (r < strings + ns and strings < r + 16):
            raise ValueError("invalid memory reservation map")
        address, size = struct.unpack_from(">QQ", data, r)
        r += 16
        if address == size == 0:
            break
    end = st + nt
    pos = st
    stack = []
    nodes = {}
    def cstr(start, stop):
        if start >= stop:
            raise ValueError("invalid FDT string offset")
        i = data.find(b"\0", start, stop)
        if i < 0:
            raise ValueError("unterminated FDT string")
        return data[start:i].decode("ascii"), i + 1
    while pos + 4 <= end:
        tok, = U32.unpack_from(data, pos)
        pos += 4
        if tok == 1:
            name, pos = cstr(pos, end)
            pos = (pos + 3) & ~3
            if "/" in name or (not stack and (name or nodes)) or (stack and not name):
                raise ValueError("invalid node name or multiple roots")
            stack.append(name)
            path = "/".join(stack) or "/"
            if path in nodes:
                raise ValueError("duplicate FDT node")
            nodes[path] = {}
        elif tok == 2:
            if not stack:
                raise ValueError("unbalanced FDT nodes")
            stack.pop()
        elif tok == 3:
            if not stack or pos + 8 > end:
                raise ValueError("invalid FDT property header")
            size, off = struct.unpack_from(">II", data, pos)
            pos += 8
            if pos + size > end or off >= ns:
                raise ValueError("invalid FDT property bounds")
            name, _ = cstr(strings + off, strings + ns)
            props = nodes["/".join(stack) or "/"]
            if not name or name in props:
                raise ValueError("invalid or duplicate property")
            props[name] = data[pos:pos + size].hex()
            pos = (pos + size + 3) & ~3
        elif tok == 4:
            continue
        elif tok == 9:
            if stack or "/" not in nodes or pos != end:
                raise ValueError("invalid FDT structure termination")
            return total, nodes
        else:
            raise ValueError(f"unknown FDT token {tok}")
    raise ValueError("missing FDT_END")

def scan(data):
    found = []
    offset = 0
    while True:
        i = data.find(MAGIC, offset)
        if i < 0:
            return found
        offset = i + 1
        try:
            size, nodes = parse(data[i:])
        except (ValueError, UnicodeError, struct.error):
            continue
        found.append({"offset": i, "size": size, "sha256": digest(data[i:i+size]), "node_count": len(nodes)})
        offset = i + size

def load(path):
    path = Path(path)
    if path.suffix.lower() == ".dts":
        # Inputs must be standalone/preprocessed DTS; dtc handles /include/.
        with tempfile.TemporaryDirectory() as t:
            out = Path(t) / "input.dtb"
            subprocess.run(["dtc", "-I", "dts", "-O", "dtb", "-o", str(out), str(path.resolve())], check=True)
            data = out.read_bytes()
    else:
        data = path.read_bytes()
    size, nodes = parse(data)
    if size != len(data):
        raise ValueError("trailing bytes; use scan and extract an individual DTB")
    return {"sha256": digest(data), "nodes": nodes}

def diff(a, b):
    result = {}
    for path in sorted(a.keys() | b.keys()):
        if path not in a or path not in b:
            result[path] = {"before": a.get(path), "after": b.get(path)}
            continue
        changes = {k: {"before": a[path].get(k), "after": b[path].get(k)}
                   for k in sorted(a[path].keys() | b[path].keys())
                   if a[path].get(k) != b[path].get(k)}
        if changes:
            result[path] = changes
    return result

def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="mode", required=True)
    s = sub.add_parser("scan")
    s.add_argument("image")
    s.add_argument("--extract-dir", type=Path)
    i = sub.add_parser("inventory")
    i.add_argument("dt")
    d = sub.add_parser("diff")
    d.add_argument("before")
    d.add_argument("after")
    a = p.parse_args()
    try:
        if a.mode == "scan":
            data = Path(a.image).read_bytes()
            matches = scan(data)
            if a.extract_dir and matches:
                a.extract_dir.mkdir(parents=True, exist_ok=False)
                for n, m in enumerate(matches):
                    (a.extract_dir / f"{n:03d}-{m['offset']:x}.dtb").write_bytes(data[m["offset"]:m["offset"]+m["size"]])
            output = {"image_sha256": digest(data), "candidates": matches, "warning": "FDT candidates only; no board/revision selection or boot-header parsing"}
            code = 0 if matches else 1
        elif a.mode == "inventory":
            output = load(a.dt)
            code = 0
        else:
            x, y = load(a.before), load(a.after)
            output = {"before_sha256": x["sha256"], "after_sha256": y["sha256"],
                      "changes": diff(x["nodes"], y["nodes"]),
                      "warning": "Raw values are hex; phandle renumbering can produce false differences. Do not copy raw phandles across trees."}
            code = 0
        print(json.dumps(output, indent=2, sort_keys=True))
        return code
    except (ValueError, OSError, struct.error, subprocess.CalledProcessError) as e:
        p.exit(2, f"{e}\n")

if __name__ == "__main__":
    raise SystemExit(main())
