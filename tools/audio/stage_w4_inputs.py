#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Stage PRIVATE, unreviewed ANNA audio candidates from exact input hashes.
Does not authorize installation or create anna_dac_config_override.h.
"""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[2]
LOCK=ROOT/"reports/audio/w4-input-provenance.json"
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock20a",type=Path,required=True)
    p.add_argument("--common",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    a=p.parse_args()
    out=a.out.resolve()
    roots={k:v.resolve() for k,v in dict(stock_kdz=a.stock20a,upstream=a.common,project=ROOT).items()}
    if out.exists() or any(out==r or r in out.parents for r in roots.values()):
        p.error("new private output outside source trees required")
    lock=json.loads(LOCK.read_text())
    sources={}
    for r in lock["records"]:
        f=roots[r["source_kind"]]/r["source_path"]
        if sha(f)!=r["sha256"]:
            p.error("input hash mismatch: "+r["source_path"])
        if r["source_kind"]=="upstream":
            rev=subprocess.check_output(["git","-C",str(a.common),"rev-parse","HEAD"],text=True).strip()
            if rev!=r["revision"]:
                p.error("upstream revision mismatch")
        sources[(r["source_kind"],r["filename"])]=(r,f)
    mrec,mixer=sources["stock_kdz","mixer_paths_tasha.xml"]
    root=ET.parse(mixer).getroot()
    paths={x.get("name"):x for x in root.findall("./path")}
    normal=paths["headphones-hifi-dac"]
    ctl={x.get("name"):x.get("value") for x in normal.findall("ctl")}
    if ctl.get("Es9018 HEADSET TYPE")!="1":
        p.error("stock normal mode evidence missing")
    if not any(x.get("name")=="Es9218 Bypass" and x.get("value")=="1"
               for x in paths["headphones"].findall("ctl")):
        p.error("stock bypass evidence missing")
    for n in ("deep-buffer-playback","low-latency-playback"):
        if not any("SEC_MI2S_RX Audio Mixer" in x.get("name","")
                   for x in paths[n+" headphones tert-mi2s-headphones"].findall("ctl")):
            p.error("stock DSP route missing")
    if "anna-ess-normal" in paths:
        p.error("unexpected pre-existing candidate")
    # Candidate order follows the existing LGE path structure: Q8 normal
    # gain/type first, Q8 headphone endpoint controls second. SEC_MI2S
    # FE->BE path is applied by CAF per-usecase. Kernel/DSP ordering and
    # electrical validity are NOT established by this composition.
    candidate=ET.SubElement(root,"path",{"name":"anna-ess-normal"})
    ET.SubElement(candidate,"path",{"name":"headphones-hifi-dac"})
    ET.SubElement(candidate,"path",{"name":"headphones"})
    # Normal 48 kHz policy candidate: do not expose packed DIRECT/COMPRESS
    # offload on the wired endpoints before source and hardware validation.
    prec,policy=sources["project","audio_policy_configuration.xml"]
    ET.register_namespace("xi","http://www.w3.org/2001/XInclude")
    pol=ET.parse(policy)
    for mp in pol.findall(".//mixPorts"):
        for child in list(mp):
            if child.get("name")=="direct_pcm": mp.remove(child)
    for route in pol.findall(".//route"):
        names=[x.strip() for x in route.get("sources","").split(",")]
        names=[n for n in names if n!="direct_pcm" and not (
            route.get("sink") in ("Wired Headphones","Wired Headset") and n=="compressed_offload")]
        route.set("sources",",".join(names))
    etc=out/"vendor/etc"; etc.mkdir(parents=True)
    final=[]
    def record(dest,source,operation):
        final.append(dict(destination=str(dest.relative_to(out)),sha256=sha(dest),
            source=source,operation=operation))
    dest=etc/mixer.name
    ET.ElementTree(root).write(dest,encoding="utf-8",xml_declaration=True)
    record(dest,mrec,"append candidate path; Q8 normal and headphone refs only")
    dest=etc/policy.name
    pol.write(dest,encoding="utf-8",xml_declaration=True)
    record(dest,prec,"remove direct_pcm and wired compressed_offload")
    r,f=sources["stock_kdz","audio_platform_info.xml"]
    dest=etc/f.name; shutil.copyfile(f,dest);record(dest,r,"stock candidate; port required")
    for r,f in sources.values():
        if not r.get("destination"):continue
        dest=out/r["destination"]
        dest.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(f,dest);record(dest,r,"exact copy; compatibility not approved")
    (out/"manifest.json").write_text(json.dumps(dict(
        status="CANDIDATE_NOT_INSTALL_AUTHORIZED",target=lock["target"],
        source_lock_sha256=sha(LOCK),files=final),indent=2)+"\n")
    print("staged",len(final),"private candidate files; no install authorization")
if __name__=="__main__":
    main()
