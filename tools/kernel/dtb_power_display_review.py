#!/usr/bin/env python3
"""Compare stock/candidate power peripherals and panel/touch DT fields.
Static identity only: never infer electrical or installation approval.
"""
import argparse
import json
from pathlib import Path
from dtb_diff import load
from dtb_set_gate import unique_index
from dtb_audio_gate import active, cells, strings, one_node, phandles, resolve, normalized_path

POWER = ("qcom,qpnp-smbcharger", "qcom,qpnp-fg", "qcom,smb1351-charger")
LIMITS = ("qcom,fastchg-current-ma", "qcom,float-voltage-mv", "qcom,maximum-icl-ma",
          "qcom,parallel-main-chg-fcc-percent", "qcom,thermal-mitigation",
          "qcom,jeita-temp-hard-limit", "qcom,charging-timeout-mins",
          "qcom,fg-cutoff-voltage-mv", "qcom,fg-cc-cv-threshold-mv",
          "qcom,thermal-coefficients", "qcom,recharge-mv")
def differences(a,b,keys):
    return sorted(k for k in keys if a.get(k) != b.get(k))

def peripherals(ns,path,legacy):
    width=3 if legacy else 4
    out={}
    for p,v in ns.items():
        if p.rsplit("/",1)[0] != path or not active(ns,p) or "reg" not in v:
            continue
        irqs={}
        if "interrupts" in v:
            ints=cells(v,"interrupts")
            names=strings(v,"interrupt-names")
            if len(ints)!=len(names)*width or len(set(names))!=len(names):
                raise ValueError("invalid peripheral IRQ geometry:"+p)
            irqs={n:ints[i*width:i*width+3] for i,n in enumerate(names)}
            flags={} if legacy else {n:ints[i*width+3] for i,n in enumerate(names)}
        else:
            flags={}
        out[p.rsplit("/",1)[1]]={"reg":cells(v,"reg"),"irqs":irqs,"flags":flags}
    return out

def target(ns,v,prop):
    vals=cells(v,prop)
    return normalized_path(resolve(ns,phandles(ns),vals[0])),vals[1:]

def subtree(ns,path):
    return {q[len(path):]: {k:v for k,v in props.items()
            if k not in ("phandle","linux,phandle")}
            for q,props in ns.items() if q==path or q.startswith(path+"/")}

def pinctrl(ns,v,prop):
    hs=phandles(ns)
    paths=[resolve(ns,hs,h) for h in cells(v,prop)]
    return [(normalized_path(p),subtree(ns,p)) for p in paths]

def config_select(ns,v):
    p=resolve(ns,phandles(ns),cells(v,"qcom,config-select")[0])
    return normalized_path(p),subtree(ns,p)

def supplies(ns,path):
    v=ns[path]; out={}
    for k in v:
        if k.endswith("-supply"):
            p,args=target(ns,v,k)
            # Re-resolve actual path for regulator binding evidence.
            q=resolve(ns,phandles(ns),cells(v,k)[0])
            out[k]={"target":p,"args":args,
                    "name":ns[q].get("regulator-name"),
                    "min":ns[q].get("regulator-min-microvolt"),
                    "max":ns[q].get("regulator-max-microvolt")}
    return out

def battery_profiles(ns):
    fg=ns[one_node(ns,"qcom,qpnp-fg")]
    p=resolve(ns,phandles(ns),cells(fg,"qcom,battery-data")[0])
    return {q.rsplit("/",1)[1]:{k:v for k,v in props.items()
            if k not in ("phandle","linux,phandle")}
            for q,props in ns.items() if q.rsplit("/",1)[0]==p and active(ns,q)}

def review(a,b):
    result={}
    for comp in POWER:
        ap,bp=one_node(a,comp),one_node(b,comp)
        av,bv=a[ap],b[bp]
        old,new=peripherals(a,ap,True),peripherals(b,bp,False)
        addr=sorted(set(old)^set(new))
        irq=[]
        nonzero_flags=[]
        for n in sorted(set(old)&set(new)):
            if old[n]["reg"]!=new[n]["reg"]: addr.append(n)
            if old[n]["irqs"]!=new[n]["irqs"]: irq.append(n)
            nonzero_flags.extend(n+":"+k for k,v in new[n]["flags"].items() if v)
        result[comp]={"limit_differences":differences(av,bv,LIMITS),
                      "peripheral_reg_differences":addr,
                      "named_irq_identity_differences":irq,
                      "candidate_nonzero_irq_flags":nonzero_flags,
                      "supply_differences":differences(supplies(a,ap),supplies(b,bp),
                                      set(supplies(a,ap))|set(supplies(b,bp)))}
    old,new=battery_profiles(a),battery_profiles(b)
    result["battery_profile_differences"]=differences(old,new,set(old)|set(new))
    result["battery_profile_count"]=[len(old),len(new)]
    old_panels={p:v for p,v in a.items() if "qcom,mdss-dsi-panel-name" in v and active(a,p)}
    panel=[]
    for p,v in old_panels.items():
        w=b.get(p,{})
        # DSI command bytes are compared, never emitted in the report.
        keys=(set(v)|set(w))-{"phandle","linux,phandle","qcom,mdss-dsi-panel-controller","qcom,config-select"}
        diffs=differences(v,w,keys)
        if "qcom,config-select" in v or "qcom,config-select" in w:
            if "qcom,config-select" not in v or "qcom,config-select" not in w or config_select(a,v)!=config_select(b,w):
                diffs.append("qcom,config-select")
        panel.append({"node":p,"property_differences":diffs})
    result["stock_panels"]=panel
    dsi=[p for p,v in a.items() if p.rsplit("/",1)[-1].startswith("qcom,mdss_dsi_ctrl") and active(a,p)]
    result["stock_dsi_controllers"]=[]
    for p in dsi:
        if p not in b: raise ValueError("missing DSI controller:"+p)
        av,bv=a[p],b[p]
        def pref(ns,v):
            return target(ns,v,"qcom,dsi-pref-prim-pan") if "qcom,dsi-pref-prim-pan" in v else None
        result["stock_dsi_controllers"].append({"node":p,
            "preferred_panel_match":pref(a,av)==pref(b,bv),
            "cell_index_match":av.get("cell-index")==bv.get("cell-index"),
            "supply_differences":differences(supplies(a,p),supplies(b,p),set(supplies(a,p))|set(supplies(b,p))),
            "gpio_differences":[k for k in sorted(set(av)|set(bv)) if (k.endswith("-gpio") or k.startswith("lge,gpio-"))
                and (k not in av or k not in bv or target(a,av,k)!=target(b,bv,k))],
            "pinctrl_differences":[k for k in ("pinctrl-0","pinctrl-1")
                if (k in av or k in bv) and (k not in av or k not in bv or pinctrl(a,av,k)!=pinctrl(b,bv,k))]})
    ap,bp=one_node(a,"lge,sw49407"),one_node(b,"lge,sw49407")
    av,bv=a[ap],b[bp]
    refs={"interrupt-parent","reset-gpio","irq-gpio","pinctrl-0","pinctrl-1"}
    result["touch"]={"properties":differences(av,bv,(set(av)|set(bv))-refs-{"phandle","linux,phandle"}),
                     "references":[k for k in sorted(refs) if k not in av or k not in bv or
                        (pinctrl(a,av,k)!=pinctrl(b,bv,k) if k.startswith("pinctrl-") else target(a,av,k)!=target(b,bv,k))]}
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("candidate_dir",type=Path); p.add_argument("stock_dir",type=Path)
    p.add_argument("--stock-manifest",type=Path,required=True)
    args=p.parse_args()
    try:
        a=unique_index((p,load(p)) for p in args.stock_dir.rglob("*.dtb"))
        b=unique_index((p,load(p)) for p in args.candidate_dir.rglob("*.dtb"))
        hashes={x["stock_sha256"] for x in json.loads(args.stock_manifest.read_text())}
        if len(hashes)!=8 or {v[1]["sha256"] for v in a.values()}!=hashes or set(a)!=set(b):
            raise ValueError("stock/candidate tuple or hash mismatch")
        rows=[]
        for k,(p,v) in sorted(b.items()):
            rows.append({"file":p.name,"tuple":list(k),"stock_sha256":a[k][1]["sha256"],
                         "candidate_sha256":v["sha256"],"review":review(a[k][1]["nodes"],v["nodes"])})
        print(json.dumps({"status":"BLOCKED","scope":"static identity review; IRQ trigger/ownership, regulator sequence, panel/touch runtime and thermal policy not proven","pairs":rows},indent=2))
    except (KeyError,ValueError,OSError) as e:
        print(json.dumps({"status":"BLOCKED","error":str(e)}))
    return 1
if __name__=="__main__":
    raise SystemExit(main())
