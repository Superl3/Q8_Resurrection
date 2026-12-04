#!/usr/bin/env python3
"""Compare pinned upstream device manifest requirements with extracted stock metadata.
Reads source configuration and Git tree metadata, not proprietary vendor blob content.
"""
import argparse,collections,hashlib,json,pathlib,re,subprocess,xml.etree.ElementTree as ET
from s4_vendor_compare import load,save,locate,filehash,audio_semantic,xml_comparison

REFS={
"android_device_lge_v20-common":"587a3fe64b091fea2040a9611563c997daf8726f",
"android_device_lge_msm8996-common":"45e3845fa4a663ee2ad9548fc590876a864ed3df",
"android_device_lge_h990":"b01e2240af978a2cbf2d4843a30b04319f77abd5",
"android_kernel_lge_msm8996":"d06f8fdaba1f951e917c71965605dd3fd4dc8734",
"proprietary_vendor_lge_v20-common":"c1b9087c0f7f2d92dc4968567a29128b14c7e5bc"}
def git(repo,*args):
    return subprocess.check_output(["git","-C",str(repo),*args])
def normalize_source(s):
    s=s.lstrip("-")
    if s.startswith("system/"):s=s[7:]
    return s
def parse_line(line):
    s=line.strip()
    if not s or s.startswith("#"):return None
    fields=s.split("|");item=fields[0].split(";");mapping=item[0].lstrip("-")
    src,sep,dst=mapping.partition(":")
    if not sep:dst=src
    return {"source":src,"destination":dst,"flags":item[1:],"pins":fields[1:]}
def githash(p):
    h=hashlib.sha1();h.update(("blob "+str(p.stat().st_size)+"\0").encode())
    with p.open("rb") as f:
        for b in iter(lambda:f.read(1024*1024),b""):h.update(b)
    return h.hexdigest()
def digest(p,alg):
    with p.open("rb") as f:return hashlib.file_digest(f,alg).hexdigest()
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("upstream",type=pathlib.Path);ap.add_argument("stock",type=pathlib.Path);ap.add_argument("out",type=pathlib.Path)
    a=ap.parse_args();inv=load(a.stock/"comparison/vendor/system-file-inventory-complete.json");files={r["path"]:r for r in inv["files"] if r["type"]=="file"}
    result={"schema_version":1,"branch":"lineage-22.2","repos":{},"manifest_matches":{},"config_comparisons":[]}
    for n,expected in REFS.items():
        repo=a.upstream/n
        actual=git(repo,"rev-parse","HEAD").decode().strip()
        if actual!=expected:raise ValueError(n+": source lock mismatch")
        owner="TheMuppets" if n.startswith("proprietary_") else "LineageOS"
        result["repos"][n]={"commit":actual,"url":"https://github.com/"+owner+"/"+n,"scope":"tree metadata only" if n.startswith("proprietary_") else "source"}
    for n in tuple(REFS)[:3]:
        repo=a.upstream/n;data=git(repo,"show","HEAD:proprietary-files.txt");rows=[]
        for line in data.decode(errors="replace").splitlines():
            r=parse_line(line)
            if not r:continue
            p=normalize_source(r["source"]);f=files.get(p)
            r["stock_path"]=p;r["stock_exists"]=f is not None
            if f:
                r["stock_sha256"]=f["sha256"]
                if r["pins"]:
                    pins=[q for q in r["pins"] if re.fullmatch(r"[a-fA-F0-9]{40}|[a-fA-F0-9]{64}",q)]
                    r["stock_matches_any_pin"]=any(digest(locate(a.stock,inv,f),"sha1" if len(q)==40 else "sha256")==q.lower() for q in pins) if pins else None
            rows.append(r)
        result["manifest_matches"][n]={"source_list_sha256":hashlib.sha256(data).hexdigest(),"entries":len(rows),"stock_source_path_present":sum(r["stock_exists"] for r in rows),"pin_match":sum(r.get("stock_matches_any_pin") is True for r in rows),"pin_mismatch":sum(r.get("stock_matches_any_pin") is False for r in rows),"rows":rows}
    # Compare actual Git object IDs without retrieving the proprietary vendor objects.
    vendor=a.upstream/"proprietary_vendor_lge_v20-common"
    objects={}
    for line in git(vendor,"ls-tree","-r","HEAD").decode().splitlines():
        lhs,path=line.split("\t",1);mode,typ,oid=lhs.split()
        if typ=="blob" and path.startswith("proprietary/"):objects[path[12:]]=oid
    rows=[]
    for path,oid in sorted(objects.items()):
        f=files.get(normalize_source(path))
        row={"upstream_path":path,"git_blob_oid":oid,"stock_exists":f is not None}
        if f:
            row.update(stock_path=f["path"],stock_sha256=f["sha256"],git_blob_equal=githash(locate(a.stock,inv,f))==oid)
        rows.append(row)
    result["v20_vendor_tree"]={"entries":len(rows),"stock_same_path":sum(r["stock_exists"] for r in rows),"same_git_blob":sum(r.get("git_blob_equal") is True for r in rows),"different_git_blob":sum(r.get("git_blob_equal") is False for r in rows),"rows":rows,"note":"Git SHA-1 blob ID comparison against local bytes; no upstream vendor blobs retrieved"}
    for repo_name,source,stock in [
        ("android_device_lge_v20-common","audio/mixer_paths_tasha.xml","vendor/etc/mixer_paths_tasha.xml"),
        ("android_device_lge_msm8996-common","audio/audio_platform_info.xml","vendor/etc/audio_platform_info.xml"),
        ("android_device_lge_msm8996-common","audio/audio_policy_configuration.xml","vendor/etc/audio_policy_configuration.xml")]:
        data=git(a.upstream/repo_name,"show","HEAD:"+source)
        row={"repo":repo_name,"path":source,"sha256":hashlib.sha256(data).hexdigest(),"stock_path":stock}
        try:
            up=audio_semantic(data);st=audio_semantic(locate(a.stock,inv,files[stock]).read_bytes())
            diff=xml_comparison(st,up)
            row.update(comparison={k:len(v) if isinstance(v,list) else v for k,v in diff.items()},upstream_dac_direct_facts=up["facts"])
        except (ET.ParseError,ValueError,OSError) as e:row["status"]="BLOCKED_XML";row["reason"]=type(e).__name__
        result["config_comparisons"].append(row)
    kernel=a.upstream/"android_kernel_lge_msm8996"
    paths=git(kernel,"ls-tree","-r","--name-only","HEAD").decode().splitlines()
    selected=[p for p in paths if re.search(r"sound/soc/codecs/es9218p?\.[ch]$|sw49407.*\.(?:c|h|dtsi)$|anna.*(?:defconfig|\.dtsi?$)",p,re.I)]
    mk=git(kernel,"show","HEAD:Makefile").decode(errors="replace")
    result["kernel_source"]={"version_fields":{k:v for k,v in re.findall(r"(?m)^(VERSION|PATCHLEVEL|SUBLEVEL|EXTRAVERSION)[ \t]*=[ \t]*([^\r\n]*)$",mk)},"selected_paths":selected,"anna_paths":[p for p in selected if "anna" in p.lower()]}
    result["notes"]=["Source path existence, Git blob identity, static config comparison and manifest pins are not ABI compatibility.","V20 product-specific calibration, board/panel wiring, modem and firmware remain model-specific.","No Android 15 linker/symbol resolution, kernel build or device test."]
    save(a.out,result)
    print(json.dumps({"repos":{k:v["commit"] for k,v in result["repos"].items()},"manifest":{k:{z:v[z] for z in ("entries","stock_source_path_present","pin_match","pin_mismatch")} for k,v in result["manifest_matches"].items()},"vendor_tree":{k:v for k,v in result["v20_vendor_tree"].items() if k!="rows"},"kernel":result["kernel_source"]["version_fields"],"configs":[{k:v for k,v in x.items() if k!="upstream_dac_direct_facts"} for x in result["config_comparisons"]]}),flush=True)
if __name__=="__main__":main()
