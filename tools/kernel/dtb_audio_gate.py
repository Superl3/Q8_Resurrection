#!/usr/bin/env python3
"""Validate anna ESS link and compare selected stock DTB offline.

A structural match is NOT proof of wiring, clock, safe gain or a bootable port.
Inputs are individual FDT v17 blobs; keep reports and firmware private.
"""
import argparse
import json
import re
import struct
from pathlib import Path

from dtb_diff import load

ESS = "dac,es9218-codec"
CARD = "qcom,msm8996-asoc-snd-tasha"
LINK = "lge,anna-es9218"
CPU = "msm-dai-q6-mi2s.1"
GPIO = ("dac,reset-gpio", "dac,hph-sw", "dac,power-gpio", "dac,ear-dbg")


def raw(props, name):
    try:
        return bytes.fromhex(props[name])
    except (KeyError, ValueError) as e:
        raise ValueError(f"missing/invalid property {name}") from e


def cells(props, name):
    data = raw(props, name)
    if len(data) % 4 or not data:
        raise ValueError(f"invalid cells: {name}")
    return list(struct.unpack(">" + "I" * (len(data) // 4), data))


def strings(props, name):
    data = raw(props, name)
    if not data.endswith(b"\0"):
        raise ValueError(f"unterminated strings: {name}")
    items = data[:-1].split(b"\0")
    if any(not item for item in items):
        raise ValueError(f"empty string: {name}")
    return [item.decode("ascii") for item in items]


def active(nodes, path):
    while True:
        props = nodes[path]
        if "status" in props and strings(props, "status") not in (["okay"], ["ok"]):
            return False
        if path == "/":
            return True
        path = path.rsplit("/", 1)[0] or "/"


def phandles(nodes):
    result = {}
    for path, props in nodes.items():
        ids = [cells(props, key) for key in ("phandle", "linux,phandle") if key in props]
        if not ids:
            continue
        if any(len(v) != 1 for v in ids) or any(v != ids[0] for v in ids):
            raise ValueError(f"conflicting phandles: {path}")
        n = ids[0][0]
        if n in (0, 0xffffffff) or n in result:
            raise ValueError(f"invalid/duplicate phandle {n}")
        result[n] = path
    return result


def resolve(nodes, handles, value):
    path = handles.get(value)
    if path is None or not active(nodes, path):
        raise ValueError(f"missing/disabled phandle {value}")
    return path


def one_node(nodes, compatible):
    matches = [p for p, v in nodes.items()
               if "compatible" in v and compatible in strings(v, "compatible")
               and active(nodes, p)]
    if len(matches) != 1:
        raise ValueError(f"expected one enabled {compatible}, got {matches}")
    return matches[0]


def normalized_path(path):
    return re.sub(r"@([0-9a-fA-F]+(?:,[0-9a-fA-F]+)*)(?=/|$)",
                  lambda m: "@" + ",".join(format(int(x, 16), "x")
                                           for x in m[1].split(",")), path)


def identity(nodes, path):
    """Preserve provider compatible/reg and parent bus identity."""
    parts = []
    while path != "/":
        props = nodes[path]
        parts.append({"path": normalized_path(path),
                      **{k: props.get(k) for k in ("compatible", "reg",
                          "#address-cells", "#size-cells", "ranges")}})
        path = path.rsplit("/", 1)[0] or "/"
    return list(reversed(parts))


def pin_state(nodes, path):
    descendants = {}
    for node, props in nodes.items():
        if node != path and not node.startswith(path + "/"):
            continue
        if not active(nodes, node):
            raise ValueError(f"disabled pin state node: {node}")
        key = normalized_path(node)
        if key in descendants:
            raise ValueError(f"ambiguous normalized pin path: {key}")
        descendants[key] = {k: v for k, v in props.items()
                            if k not in ("phandle", "linux,phandle")}
    if not any("pins" in p for p in descendants.values()):
        raise ValueError(f"pin state lacks physical pin selector: {path}")
    provider = path
    while provider != "/" and "compatible" not in nodes[provider]:
        provider = provider.rsplit("/", 1)[0] or "/"
    if provider == "/" or "reg" not in nodes[provider]:
        raise ValueError(f"pin state lacks identified controller: {path}")
    return {"controller": identity(nodes, provider), "nodes": descendants}


def board_tuple(nodes):
    out = {}
    for key, prop, width in (("msm_id", "qcom,msm-id", 2),
                             ("board_id", "qcom,board-id", 2),
                             ("pmic_id", "qcom,pmic-id", 4)):
        values = cells(nodes["/"], prop)
        if len(values) != width:
            raise ValueError(f"ambiguous {prop}: expected {width} cells")
        out[key] = values
    return out


def inspect(nodes, require_link=True):
    handles = phandles(nodes)
    ess = one_node(nodes, ESS)
    card = one_node(nodes, CARD)
    ep, cp = nodes[ess], nodes[card]
    if cells(ep, "reg") != [0x48]:
        raise ValueError("ES9218 reg must equal 0x48")
    parent = ess.rsplit("/", 1)[0] or "/"
    if cells(nodes[parent], "#address-cells") != [1] or cells(nodes[parent], "#size-cells") != [0]:
        raise ValueError("unexpected ESS parent address geometry")
    if require_link:
        link = cells(cp, LINK)
        if len(link) != 1 or resolve(nodes, handles, link[0]) != ess:
            raise ValueError("anna codec phandle does not resolve to ES9218")
    names, refs = strings(cp, "asoc-cpu-names"), cells(cp, "asoc-cpu")
    if len(names) != len(refs) or names.count(CPU) != 1:
        raise ValueError("missing/ambiguous secondary MI2S CPU mapping")
    cpu = resolve(nodes, handles, refs[names.index(CPU)])
    dp = nodes[cpu]
    if "qcom,msm-dai-q6-mi2s" not in strings(dp, "compatible") or cells(dp, "qcom,msm-dai-q6-mi2s-dev-id") != [1]:
        raise ValueError("CPU target is not secondary MI2S")
    rx, tx = cells(dp, "qcom,msm-mi2s-rx-lines"), cells(dp, "qcom,msm-mi2s-tx-lines")
    if len(rx) != 1 or len(tx) != 1 or not rx[0] or not tx[0]:
        raise ValueError("invalid MI2S data line mask")
    pin_names = strings(dp, "pinctrl-names")
    if pin_names.count("default") != 1 or pin_names.count("idle") != 1:
        raise ValueError("secondary MI2S requires default/idle pinctrl")
    pins = {}
    for state in ("default", "idle"):
        pins[state] = [pin_state(nodes, resolve(nodes, handles, n))
                       for n in cells(dp, f"pinctrl-{pin_names.index(state)}")]
    gpios, gpio_pins = {}, {}
    for name in GPIO:
        spec = cells(ep, name)
        provider = resolve(nodes, handles, spec[0])
        props = nodes[provider]
        n = cells(props, "#gpio-cells")
        if len(n) != 1 or len(spec) != 1 + n[0] or props.get("gpio-controller") != "":
            raise ValueError(f"invalid GPIO specifier {name}")
        gpios[name] = {"provider": identity(nodes, provider), "args": spec[1:]}
        # QPNP GPIO numbers are mapped to PMIC peripheral register blocks.
        # Retain the actual enabled pin configuration, not just the specifier.
        if "qcom,qpnp-pin" in strings(props, "compatible"):
            children = [(q, v) for q, v in nodes.items()
                        if q.rsplit("/", 1)[0] == provider
                        and "qcom,pin-num" in v
                        and cells(v, "qcom,pin-num") == [spec[1]]
                        and active(nodes, q)]
            if len(children) != 1 or "reg" not in children[0][1]:
                raise ValueError(f"missing/ambiguous PMIC GPIO pin: {name}")
            q, v = children[0]
            gpio_pins[name] = {"path": normalized_path(q),
                               "props": {k: val for k, val in v.items()
                                         if k not in ("phandle", "linux,phandle")}}

    return {**board_tuple(nodes), "ess": normalized_path(ess),
            "controller": identity(nodes, parent),
            "sound": normalized_path(card), "cpu": normalized_path(cpu),
            "rx_lines": rx, "tx_lines": tx, "pins": pins, "gpios": gpios,
            "gpio_pins": gpio_pins}


def compare_stock(stock, candidate):
    keys = ("board_id", "msm_id", "pmic_id", "controller",
            "rx_lines", "tx_lines", "pins", "gpios", "gpio_pins")
    return [k for k in keys if stock[k] != candidate[k]]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("candidate", type=Path)
    p.add_argument("--stock", type=Path)
    a = p.parse_args()
    try:
        c = load(a.candidate)
        result = inspect(c["nodes"])
        report = {"status": "STATIC_VERIFIED", "candidate_sha256": c["sha256"], "candidate": result,
                  "scope": "DT structure only; not device, electrical or build verification"}
        if a.stock:
            s = load(a.stock)
            reference = inspect(s["nodes"], require_link=False)
            differences = compare_stock(reference, result)
            report.update(stock_sha256=s["sha256"], stock=reference, differences=differences)
            if differences:
                report["status"] = "BLOCKED"
                print(json.dumps(report, indent=2))
                return 1
        else:
            report["warning"] = "No stock comparison; wiring/revision not verified."
        print(json.dumps(report, indent=2))
        return 0
    except (ValueError, OSError, UnicodeError, struct.error) as e:
        print(json.dumps({"status": "BLOCKED", "error": str(e)}))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
