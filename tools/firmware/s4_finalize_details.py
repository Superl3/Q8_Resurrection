#!/usr/bin/env python3
"""Additional evidence comparison for exact S1 paths, ramdisk, VINTF and HALs."""
import argparse,collections,hashlib,json,pathlib,re,subprocess,xml.etree.ElementTree as ET
from s4_vendor_compare import load,save,locate,filehash,audio_semantic,xml_comparison,elf_dynamic
def parse_hal_manifest(p):
    root=ET.parse(p).getroot()
    return {"root":root.tag,"version":root.get("version"),"type":root.get("type"),"hal":[{"name":h.findtext("name"),"format":h.get("format"),"transport":h.findtext("transport"),"versions":[x.text for x in h.findall("version")],"interfaces":[{"name":i.findtext("name"),"instances":[v.text for v in i.findall("instance")]} for i in h.findall("interface")],"fqnames":[x.text for x in h.findall("fqname")]} for h in root.findall("hal")]}
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("old",type=pathlib.Path);ap.add_argument("new",type=pathlib.Path);ap.add_argument("s1",type=pathlib.Path);ap.add_argument("out",type=pathlib.Path);a=ap.parse_args()
    old=load(a.old/"system-file-inventory.json");new=load(a.new/"comparison/vendor/system-file-inventory-complete.json")
    f={x["path"]:x for x in new["files"] if x["type"]=="file"};g={x["path"]:x for x in old["files"] if x["type"]=="file"}
    r={"schema_version":1,"stock20j":{},"readelf":{},"ramdisk":{},"vintf":{}}
    s1=a.s1
    def s1out(n):return (s1/n).read_bytes().split(b"--- STDERR ---")[0].strip()
    alias=dict(re.findall(r"\b([A-Za-z0-9_]+) -> /dev/block/(sd[a-z]\d+)",s1out("partition__by_name.txt").decode()))
    sizes={n:int(x)*1024 for x,n in re.findall(r"(?m)^\s*\d+\s+\d+\s+(\d+)\s+(sd[a-z]\d+)\s*$",s1out("partition__proc_partitions.txt").decode())}
    val=load(a.new/"firmware-public-inventory.json")
    r["stock20j"]["partitions"]=[{"lun":int(lun),"name":q["name"],"oreo_bytes":q["bytes"],"live_bytes":sizes.get(alias.get(q["name"])),"match":sizes.get(alias.get(q["name"]))==q["bytes"] if alias.get(q["name"]) in sizes else None} for lun,gp in val["gpts"].items() for q in gp["partitions"]]
    r["stock20j"]["audio_xml"]={}
    for n in ("audio_platform_info.xml","mixer_paths_tasha.xml","audio_policy_configuration.xml"):
        p="vendor/etc/"+n;row=f[p]
        current=audio_semantic(locate(a.new,new,row).read_bytes());live=audio_semantic(s1out("audio__vendor_"+n+".txt"))
        d=xml_comparison(current,live)
        d["stock20j_log_sha256"]=filehash(s1/("audio__vendor_"+n+".txt"))
        d["scope"]="exact logical path, captured text normalization (no original file hash)"
        r["stock20j"]["audio_xml"][p]=d
    # Compare text policy file after whitespace normalization; comments retained.
    n="audio_policy.conf";p="vendor/etc/"+n
    live=s1out("audio__vendor_"+n+".txt");cur=locate(a.new,new,f[p]).read_bytes()
    def norm(v):return b"\n".join(x.strip() for x in v.splitlines() if x.strip())
    r["stock20j"]["audio_policy_conf"]={"normalized_text_match":norm(live)==norm(cur),"stock20j_log_sha256":filehash(s1/("audio__vendor_"+n+".txt")),"scope":"captured text, not raw bytes"}
    sizes={n:int(v) for v,n in re.findall(r"(?m)^-\S+\s+\d+\s+\S+\s+\S+\s+(\d+)\s+[\d-]+\s+[\d:]+\s+(/vendor/lib(?:64)?/hw/audio\.primary\.msm8996\.so)\s*$",s1out("audio__vendor_hal.txt").decode())}
    r["stock20j"]["audio_hal_sizes"]=[{"path":p,"oreo_bytes":f[p[1:]]["bytes"],"live_bytes":n,"same_size":f[p[1:]]["bytes"]==n,"live_sha256":None} for p,n in sorted(sizes.items())]
    for label,root,inv,files,prefix in (("10h",a.old,old,g,""),("20a",a.new,new,f,"vendor/")):
        for lib in ("lib","lib64"):
            p=prefix+lib+"/hw/audio.primary.msm8996.so";local=locate(root,inv,files[p])
            d=elf_dynamic(local)
            raw=subprocess.check_output(["readelf","-dW",str(local)],text=True)
            needs=re.findall(r"\(NEEDED\).*Shared library: \[([^\]]+)\]",raw)
            r["readelf"][label+":"+p]={"needed_equal":needs==d["needed"],"needed":needs,"sha256":files[p]["sha256"]}
            if needs!=d["needed"]:raise ValueError("readelf mismatch")
    for name in ("vendor/manifest.xml","vendor/compatibility_matrix.xml"):
        if name in f:r["vintf"][name]={"sha256":f[name]["sha256"],"structure":parse_hal_manifest(locate(a.new,new,f[name]))}
    for stem in ("4.boot","4.recovery","0.laf"):
        aa=load(a.old/"boot-analysis"/(stem+"-sections")/"ramdisk-inventory.json")
        bb=load(a.new/"comparison/boot-v2/boot-sections"/stem/"ramdisk-inventory.json")
        ma={x.get("path",x.get("name")):x for x in aa};mb={x.get("path",x.get("name")):x for x in bb}
        rows=[]
        for p in sorted(ma.keys()|mb.keys()):
            x,y=ma.get(p),mb.get(p)
            rows.append({"path":p,"old_sha256":x.get("sha256") if x else None,"new_sha256":y.get("sha256") if y else None,"status":"SAME" if x and y and (x.get("sha256"),x.get("mode"),x.get("bytes"))==(y.get("sha256"),y.get("mode"),y.get("bytes")) else "CHANGED" if x and y else "ADDED" if y else "REMOVED"})
        r["ramdisk"][stem]={"counts":dict(collections.Counter(x["status"] for x in rows)),"rows":rows}
    save(a.out,r)
    print(json.dumps({"live_partition_matches":sum(x["match"] is True for x in r["stock20j"]["partitions"]),"live_partition_total":len(r["stock20j"]["partitions"]),"audio_policy_conf_match":r["stock20j"]["audio_policy_conf"]["normalized_text_match"],"audio_hal_sizes":r["stock20j"]["audio_hal_sizes"],"readelf_pass":sum(x["needed_equal"] for x in r["readelf"].values()),"vintf_hals":{k:len(v["structure"]["hal"]) for k,v in r["vintf"].items()},"ramdisk_counts":{k:v["counts"] for k,v in r["ramdisk"].items()}}),flush=True)
if __name__=="__main__":main()
