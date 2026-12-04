#!/usr/bin/env python3
"""Compare Linux Kconfig files; gate required symbols after olddefconfig."""
import argparse
import json
import re
from pathlib import Path

SET = re.compile(r'^(CONFIG_[A-Za-z0-9_]+)=(.*)$')
UNSET = re.compile(r'^# (CONFIG_[A-Za-z0-9_]+) is not set$')
VALUE = re.compile(r'("(?:\\.|[^"\\])*"|[^\s#]+)(?:\s+#.*)?$')

def read_config(path):
    result = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        line = line.strip()
        m = UNSET.fullmatch(line)
        if m:
            key, val = m[1], "n"
        elif (m := SET.fullmatch(line)):
            key = m[1]
            value = VALUE.fullmatch(m[2])
            if not value:
                raise ValueError(f"{path}: invalid config value: {line}")
            val = value[1]
        else:
            continue
        if key in result and result[key] != val:
            raise ValueError(f"{path}: conflicting duplicate {key}")
        result[key] = val
    if not result:
        raise ValueError(f"{path}: no config symbols")
    return result

def compare(a, b):
    return {k: {"before": a.get(k), "after": b.get(k)}
            for k in sorted(a.keys() | b.keys()) if a.get(k) != b.get(k)}

def gate(config, expected, anna=False):
    failures = []
    for k, v in sorted(expected.items()):
        actual = config.get(k)
        if actual != v and not (v == "n" and actual is None):
            failures.append(f"{k}: expected {v}, got {actual}")
    if anna:
        for k in ("CONFIG_ARCH_MSM8996", "CONFIG_MACH_LGE", "CONFIG_MACH_MSM8996_ANNA"):
            if config.get(k) != "y":
                failures.append(f"{k} must be y")
        for k, v in sorted(config.items()):
            if k.startswith("CONFIG_MACH_MSM8996_") and k != "CONFIG_MACH_MSM8996_ANNA" and v in ("y", "m"):
                failures.append(f"foreign board symbol: {k}={v}")
        for k in ("CONFIG_DIRTYSANTA_FIXUP", "CONFIG_LGE_DIRTY_ABOOT_FIXUP", "CONFIG_CMDLINE_SEARCHREPLACE"):
            if config.get(k) in ("y", "m"):
                failures.append(f"foreign boot workaround: {k}")
        if config.get("CONFIG_SND_SOC_ES9218P") in ("y", "m"):
            failures.append("anna ES9218P variant is not established")
        if config.get("CONFIG_SND_SOC_ES9018") in ("y", "m"):
            for k in ("CONFIG_SND_SOC_ES9018", "CONFIG_SND_USE_SEC_MI2S"):
                if config.get(k) != "y":
                    failures.append(f"{k} must be built-in for anna audio")
    return failures

def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="mode", required=True)
    d = sub.add_parser("diff")
    d.add_argument("before")
    d.add_argument("after")
    n = sub.add_parser("normalize")
    n.add_argument("input")
    g = sub.add_parser("require")
    g.add_argument("actual")
    g.add_argument("expected", nargs="+")
    g.add_argument("--anna", action="store_true")
    a = p.parse_args()
    try:
        if a.mode == "diff":
            print(json.dumps(compare(read_config(a.before), read_config(a.after)), indent=2))
            return 0
        if a.mode == "normalize":
            for k, v in sorted(read_config(a.input).items()):
                print(f"# {k} is not set" if v == "n" else f"{k}={v}")
            return 0
        actual = read_config(a.actual)
        expected = {}
        for path in a.expected:
            expected.update(read_config(path))
        failures = gate(actual, expected, a.anna)
        print(json.dumps({"failures": failures, "scope": "Kconfig symbols only"}, indent=2))
        return int(bool(failures))
    except (OSError, ValueError) as e:
        p.exit(2, f"{e}\n")

if __name__ == "__main__":
    raise SystemExit(main())
