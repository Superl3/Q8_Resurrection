#!/usr/bin/env python3
"""Match individual ANNA DTBs to hash-pinned stock blobs by exact full tuple.

This is an audio structure check, not a hardware/install authorization.
"""
import argparse
import json
from pathlib import Path
from dtb_diff import load
from dtb_audio_gate import board_tuple, inspect, compare_stock


def key(nodes):
    t = board_tuple(nodes)
    return tuple(t["msm_id"] + t["board_id"] + t["pmic_id"])


def unique_index(blobs):
    result = {}
    for path, blob in blobs:
        k = key(blob["nodes"])
        if k in result:
            raise ValueError(f"ambiguous duplicate tuple: {k}")
        result[k] = (path, blob)
    if not result:
        raise ValueError("empty DTB set")
    return result


def compare_set(candidates, stocks, expected_hashes):
    s = unique_index(stocks)
    c = unique_index(candidates)
    if set(v[1]["sha256"] for v in s.values()) != expected_hashes:
        raise ValueError("stock set does not match the pinned stock hashes")
    if set(c) != set(s):
        raise ValueError("candidate tuple set differs from pinned stock set")
    rows = []
    for k, (path, blob) in sorted(c.items()):
        _, stock = s[k]
        candidate = inspect(blob["nodes"])
        reference = inspect(stock["nodes"], require_link=False)
        diffs = compare_stock(reference, candidate)
        rows.append({"file": Path(path).name, "tuple": list(k),
                     "candidate_sha256": blob["sha256"],
                     "stock_sha256": stock["sha256"], "differences": diffs,
                     "status": "BLOCKED" if diffs else "STATIC_VERIFIED"})
    return rows


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("candidate_dir", type=Path)
    p.add_argument("stock_dir", type=Path)
    p.add_argument("--stock-manifest", type=Path, required=True,
                   help="F stock-comparison JSON with stock_sha256 for all eight tuples")
    a = p.parse_args()
    try:
        hashes = {r["stock_sha256"] for r in json.loads(a.stock_manifest.read_text())}
        if len(hashes) != 8:
            raise ValueError("expected eight unique pinned stock DTBs")
        c = [(p, load(p)) for p in sorted(a.candidate_dir.rglob("*.dtb"))]
        s = [(p, load(p)) for p in sorted(a.stock_dir.rglob("*.dtb"))]
        rows = compare_set(c, s, hashes)
        blocked = any(r["differences"] for r in rows)
        print(json.dumps({"status": "BLOCKED" if blocked else "STATIC_VERIFIED",
                          "scope": "audio DT structure only; install not authorized",
                          "pairs": rows}, indent=2))
        return int(blocked)
    except (ValueError, KeyError, OSError, UnicodeError) as e:
        print(json.dumps({"status": "BLOCKED", "error": str(e)}))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
