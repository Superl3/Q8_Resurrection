#!/usr/bin/env python3
"""Detect known ANNA charger binding gaps; never authorizes installation."""
import argparse
import json
from pathlib import Path
from dtb_diff import load
from dtb_audio_gate import active, cells, strings, one_node, board_tuple

TABLES = tuple(f"somc,thermal-mitigation-usb-{v}v" for v in range(5, 10)) + (
    "somc,thermal-engine-fastchg-current",)
THRESHOLDS = tuple(f"somc,fastchg-{t}-threshold" for t in
                   ("cold", "cool", "warm", "hot"))
CURRENTS = ("somc,fastchg-warm-current-ma", "somc,fastchg-cool-current-ma")
LEGACY = ("lge,charging_controller", "lge,monitor-thermal")


def signed(n):
    return n if n < 2**31 else n - 2**32


def scalar(props, name):
    v = cells(props, name)
    if len(v) != 1:
        raise ValueError(f"not a scalar: {name}")
    return v[0]


def inspect_power(nodes, config):
    issues = []
    path = one_node(nodes, "qcom,qpnp-smbcharger")
    props = nodes[path]
    legacy = [p for p, v in nodes.items() if "compatible" in v
              and any(x in strings(v, "compatible") for x in LEGACY)
              and active(nodes, p)]
    if legacy:
        # At the pinned 4.4 source revision neither legacy compatible has a consumer.
        issues.append("legacy_policy_nodes_without_consumer")
    if scalar(props, "qcom,jeita-temp-hard-limit") == 0 and legacy:
        issues.append("jeita_hard_limit_disabled_without_ported_policy")
    if "CONFIG_QPNP_SMBCHARGER_EXTENSION=y" in config:
        table_lengths = []
        for name in TABLES:
            if name not in props:
                issues.append("missing:" + name)
            else:
                table_lengths.append(len(cells(props, name)))
        if table_lengths and len(set(table_lengths)) != 1:
            issues.append("inconsistent_thermal_table_lengths")
        if "CONFIG_LGE_FIX_BATT_TEMP_READING=y" in config:
            thresh = []
            for name in THRESHOLDS:
                if name not in props:
                    issues.append("missing:" + name)
                else:
                    thresh.append(signed(scalar(props, name)))
            if len(thresh) == len(THRESHOLDS) and not all(a < b for a, b in zip(thresh, thresh[1:])):
                issues.append("nonincreasing_temperature_thresholds")
            for name in CURRENTS:
                if name not in props:
                    issues.append("missing:" + name)
                else:
                    scalar(props, name)
    else:
        # The baseline's legacy policy has not been ported to the fallback either.
        issues.append("unreviewed_charger_policy_variant")
    return {"tuple": board_tuple(nodes), "legacy_nodes": legacy,
            "issues": issues, "status": "BLOCKED" if issues else "STATIC_VERIFIED"}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("candidate_dir", type=Path)
    p.add_argument("resolved_config", type=Path)
    a = p.parse_args()
    try:
        config = set(a.resolved_config.read_text().splitlines())
        paths = sorted(a.candidate_dir.rglob("*.dtb"))
        if not paths:
            raise ValueError("empty DTB set")
        rows = []
        for path in paths:
            blob = load(path)
            rows.append({"file": path.name, "sha256": blob["sha256"],
                         **inspect_power(blob["nodes"], config)})
        blocked = any(row["issues"] for row in rows)
        print(json.dumps({"status": "BLOCKED" if blocked else "STATIC_VERIFIED",
                          "scope": "pinned driver binding audit only; not electrical approval",
                          "rows": rows}, indent=2))
        return int(blocked)
    except (ValueError, KeyError, UnicodeError, OSError) as e:
        print(json.dumps({"status": "BLOCKED", "error": str(e)}))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
