#!/usr/bin/env python3
"""Compare sanitized DZ metadata emitted by pinned KDZTool. No device or write operations."""
import argparse
import json
from pathlib import Path
import sys

FIELDS = ("model_name", "swfv", "target_product", "operator_code",
          "is_ufs", "signed_security", "anti_rollback_ver")


def summarize(path):
    if not path.is_file() or path.is_symlink() or path.stat().st_size > 64 * 1024 * 1024:
        raise ValueError("expected bounded local metadata.json")
    dz = json.loads(path.read_text(encoding="utf-8"))["dz"]
    result = {key: dz.get(key) for key in FIELDS}
    arb = result["anti_rollback_ver"]
    if type(arb) is not int or not 0 <= arb <= 0xffffffff:
        result["anti_rollback_ver"] = None
    return result


def compare(old, new):
    a, b = old["anti_rollback_ver"], new["anti_rollback_ver"]
    relation = "UNKNOWN" if a is None or b is None else (
        "LOWER_OLD_METADATA" if a < b else "EQUAL" if a == b else "HIGHER_OLD_METADATA")
    return {"old": old, "new": new, "metadata_arb_relation": relation,
            "device_fuse": "UNKNOWN", "signature_verified": False,
            "downgrade_authorized": False}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("old", type=Path)
    p.add_argument("new", type=Path, nargs="?")
    a = p.parse_args(argv)
    try:
        old = summarize(a.old)
        result = compare(old, summarize(a.new)) if a.new else {
            "metadata": old, "device_fuse": "UNKNOWN", "signature_verified": False}
        print(json.dumps(result, indent=2, sort_keys=True))
        return 0
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        print(f"BLOCKED: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
