#!/usr/bin/env python3
"""Review exact X800L20a -> pinned 4.4 GPIO address/binding differences.

The result is deliberately split: physical address identity may match while
controller IRQ/ownership migration still requires review. No install approval.
"""
import argparse
import json
import struct
from pathlib import Path
from dtb_diff import load
from dtb_audio_gate import (active, cells, strings, phandles, resolve, one_node,
                            normalized_path, inspect, compare_stock, ESS, GPIO)
from dtb_set_gate import unique_index

ARB = "/soc/qcom,spmi@400f000"
REG_NAMES = ["core", "chnls", "obsrvr", "intr", "cnfg"]


def arbiter(nodes, legacy):
    p = nodes[ARB]
    if not active(nodes, ARB) or strings(p, "compatible") != ["qcom,spmi-pmic-arb"]:
        raise ValueError("unexpected SPMI controller")
    if strings(p, "reg-names") != REG_NAMES:
        raise ValueError("SPMI register resource names/order changed")
    regs = cells(p, "reg")
    if len(regs) != 10 or regs[0] != 0x400f000:
        raise ValueError("SPMI register geometry")
    expected = [1 if legacy else 2]
    if cells(p, "#address-cells") != expected or cells(p, "#size-cells") != [0]:
        raise ValueError("SPMI bus cell geometry")
    prefix = "qcom,pmic-arb-" if legacy else "qcom,"
    ee, channel = cells(p, prefix+"ee"), cells(p, prefix+"channel")
    if len(ee) != 1 or len(channel) != 1 or ee[0] > 5 or channel[0] > 5:
        raise ValueError("invalid SPMI execution environment/channel")
    if regs[1] != (0x1000 if legacy else 0xc00):
        raise ValueError("unexpected core resource length")
    if legacy:
        if cells(p, "qcom,pmic-arb-max-peripherals") != [256]:
            raise ValueError("unexpected legacy peripheral count")
    else:
        if strings(p, "interrupt-names") != ["periph_irq"]:
            raise ValueError("missing periph_irq")
        if (regs[1]-0x800)//4 != 256:
            raise ValueError("incorrect v2/v3 channel-map capacity")
    if cells(p, "#interrupt-cells") != [3 if legacy else 4]:
        raise ValueError("unexpected IRQ binding cell count")
    return {"resources": [[regs[i], regs[i+1]] for i in range(0,10,2)],
            "channel": channel[0], "ee": ee[0],
            "irq": cells(p, "interrupts"),
            "irq_cells": cells(p, "#interrupt-cells")[0],
            "reserved_channel": cells(p,"qcom,reserved-chan")[0] if "qcom,reserved-chan" in p else None}


def endpoint(nodes, prop, legacy):
    ess = one_node(nodes, ESS)
    sp = cells(nodes[ess], prop)
    provider = resolve(nodes, phandles(nodes), sp[0])
    p = nodes[provider]
    if len(sp) != 3 or cells(p, "#gpio-cells") != [2] or p.get("gpio-controller") != "":
        raise ValueError("unexpected GPIO cells")
    comp = strings(p,"compatible")
    if comp == ["qcom,msm8996-pinctrl"]:
        return {"kind":"TLMM","controller":normalized_path(provider),
                "reg":cells(p,"reg"),"pin":sp[1],"flags":sp[2]}
    if comp != ["qcom,qpnp-pin"]:
        raise ValueError("unrecognized GPIO controller")
    parent = provider.rsplit("/",1)[0]
    if parent.rsplit("/",1)[0] != ARB:
        raise ValueError("unexpected PMIC parent")
    pmic = nodes[parent]
    reg = cells(pmic, "reg")
    if legacy:
        if (len(reg) != 1 or pmic.get("spmi-slave-container") != "" or
            p.get("spmi-dev-container") != "" or
            cells(pmic,"#address-cells") != [1] or cells(pmic,"#size-cells") != [1]):
            raise ValueError("unexpected legacy PMIC binding")
    else:
        if (len(reg) != 2 or reg[1] != 0 or
            "qcom,spmi-pmic" not in strings(pmic,"compatible") or
            cells(pmic,"#address-cells") != [2] or cells(pmic,"#size-cells") != [0]):
            raise ValueError("unexpected 4.4 PMIC binding")
    sid = reg[0]
    if sid > 15:
        raise ValueError("invalid SPMI USID")
    children = [(q,v) for q,v in nodes.items()
                if q.rsplit("/",1)[0] == provider and "qcom,pin-num" in v
                and cells(v,"qcom,pin-num") == [sp[1]] and active(nodes,q)]
    if len(children) != 1:
        raise ValueError("GPIO pin child missing or ambiguous")
    q,v = children[0]
    regs = cells(v,"reg")
    if len(regs) != 2 or regs[0] > 0xffff or regs[1] != 0x100:
        raise ValueError("invalid QPNP peripheral register range")
    return {"kind":"QPNP", "controller":normalized_path(provider),
            "usid":sid,"offset":regs[0],"size":regs[1],
            "pin":sp[1],"flags":sp[2],
            "pin_properties":{k:val for k,val in v.items() if k not in ("phandle","linux,phandle")}}


def review(stock, candidate):
    a,b = arbiter(stock,True),arbiter(candidate,False)
    problems = []
    # All resource base addresses and all non-core resource sizes must match.
    # The known core length change is reviewed separately: the 4.4 driver
    # derives 256 entries from 0xc00 with the v2/v3 0x800+4*n mapping.
    if a["resources"][0][0] != b["resources"][0][0] or a["resources"][1:] != b["resources"][1:]:
        problems.append("resource_address_or_noncore_size_changed")
    if (a["ee"],a["channel"]) != (b["ee"],b["channel"]):
        problems.append("arbiter_execution_environment_changed")
    if len(a["irq"]) != 3 or len(b["irq"]) != 3 or a["irq"][:2] != b["irq"][:2]:
        problems.append("arbiter_irq_identity_changed")
    pins={}
    for name in GPIO:
        old,new=endpoint(stock,name,True),endpoint(candidate,name,False)
        pins[name]={"stock":old,"candidate":new,"match":old==new}
        if old!=new:
            problems.append("gpio_endpoint_changed:"+name)
    # Do not normalize away IRQ flags or reserved-channel changes.
    pending=["runtime_arbiter_version_and_apid_ownership_unverified",
             "legacy_to_4_4_peripheral_irq_translation_unverified"]
    if a["irq"] != b["irq"]: pending.append("summary_irq_flags_changed")
    if a["reserved_channel"] != b["reserved_channel"]: pending.append("reserved_channel_binding_changed")
    # Retain old strict comparison as independent evidence.
    diffs=compare_stock(inspect(stock,False),inspect(candidate))
    return {"gpio_address_status":"BLOCKED" if problems else "STATIC_VERIFIED",
            "hardware_status":"BLOCKED","problems":problems,"pending":pending,
            "raw_audio_differences":diffs,"arbiter":{"stock":a,"candidate":b},
            "endpoints":pins}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("candidate_dir",type=Path)
    p.add_argument("stock_dir",type=Path)
    p.add_argument("--stock-manifest",type=Path,required=True)
    a=p.parse_args()
    try:
        stock=unique_index((p,load(p)) for p in sorted(a.stock_dir.rglob("*.dtb")))
        candidate=unique_index((p,load(p)) for p in sorted(a.candidate_dir.rglob("*.dtb")))
        expected={r["stock_sha256"] for r in json.loads(a.stock_manifest.read_text())}
        if len(expected)!=8 or {v[1]["sha256"] for v in stock.values()}!=expected or set(stock)!=set(candidate):
            raise ValueError("tuple/hash set mismatch")
        rows=[]
        for key,(path,blob) in sorted(candidate.items()):
            _,s=stock[key]
            rows.append({"file":path.name,"tuple":list(key),
                         "candidate_sha256":blob["sha256"],"stock_sha256":s["sha256"],
                         **review(s["nodes"],blob["nodes"])})
        print(json.dumps({"status":"BLOCKED","scope":"static GPIO address review, not install approval","pairs":rows},indent=2))
        return 1  # Explicitly not an authorization gate.
    except (ValueError,KeyError,OSError,UnicodeError,struct.error) as e:
        print(json.dumps({"status":"BLOCKED","error":str(e)}))
        return 1

if __name__=="__main__":
    raise SystemExit(main())
