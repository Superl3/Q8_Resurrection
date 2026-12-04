#!/usr/bin/env python3
"""Compare verified extracted stock partitions, kernel configs and FDT candidates.
All paths local. No boot, device access, or proprietary payload publication.
"""
import argparse,collections,ctypes,ctypes.util,gzip,hashlib,json,os,pathlib,re,stat,struct,subprocess,zlib

def load(p): return json.loads(p.read_text(encoding="utf-8-sig"))
def save(p,x): p.write_text(json.dumps(x,indent=2,sort_keys=True)+"\n",encoding="utf-8")
def sha(b):return hashlib.sha256(b).hexdigest()
def filehash(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def diff_map(a,b):
    return {"same":sorted(k for k in a.keys()&b.keys() if a[k]==b[k]),
            "changed":sorted(k for k in a.keys()&b.keys() if a[k]!=b[k]),
            "added":sorted(b.keys()-a.keys()),"removed":sorted(a.keys()-b.keys())}
def load_fdt(b):
    if len(b)<40:raise ValueError("short FDT")
    magic,total,so,st,rsv,ver,compat,_,slen,structlen=struct.unpack_from(">10I",b)
    if magic!=0xd00dfeed or ver!=17 or compat>17 or total!=len(b) or not 40<=rsv<so<=so+structlen<=st<=st+slen<=total or so%4:raise ValueError("unsupported FDT")
    if not any(struct.unpack_from(">QQ",b,i)==(0,0) for i in range(rsv,so-15,16)):raise ValueError("bad reservation terminator")
    data=b[so:so+structlen]; names=b[st:st+slen]; p=0; stack=[]; nodes={}; ended=False
    def cstr(d,i):
        if not 0<=i<len(d):raise ValueError("bad string offset")
        j=d.index(b"\0",i);return d[i:j].decode("ascii"),j+1
    while p+4<=len(data):
        t=struct.unpack_from(">I",data,p)[0];p+=4
        if t==1:
            name,j=cstr(data,p);p=(j+3)&~3
            if (not stack and name) or (stack and (not name or "/" in name)) or len(stack)>=128:raise ValueError("bad node")
            stack.append(name);path="/"+"/".join(stack[1:])
            if path in nodes:raise ValueError("duplicate node")
            nodes[path]={}
        elif t==2:
            if not stack:raise ValueError("unbalanced")
            stack.pop()
        elif t==3:
            if not stack or p+8>len(data):raise ValueError("bad property")
            size,idx=struct.unpack_from(">II",data,p);p+=8
            if p+size>len(data):raise ValueError("bad size")
            name,_=cstr(names,idx);path="/"+"/".join(stack[1:])
            if name in nodes[path]:raise ValueError("duplicate property")
            nodes[path][name]=data[p:p+size];p=(p+size+3)&~3
        elif t==4:pass
        elif t==9:
            if stack or p!=len(data):raise ValueError("bad FDT end")
            ended=True;break
        else:raise ValueError("bad token")
    if not ended or "/" not in nodes:raise ValueError("bad FDT")
    return nodes
def cells(v):
    return list(struct.unpack(">"+"I"*(len(v)//4),v)) if v and len(v)%4==0 else []
def strings(v):
    if not v or v[-1]!=0:return []
    try:return v[:-1].decode("ascii").split("\0")
    except UnicodeError:return []
def node_category(path,props):
    s=path.lower()+" "+" ".join(strings(props.get("compatible",b""))).lower()+" "+" ".join(strings(props.get("qcom,mdss-dsi-panel-name",b""))).lower()
    if "es9218" in s:return "dac"
    if any(x in s for x in ("sw49407","touch","synaptics","lgsic")):return "touch_display" if "sw49407" in s else "touch"
    if any(x in s for x in ("mdss","dsi-panel","dsi@","display","panel@")):return "display"
    if any(x in s for x in ("thermal","charger","battery","fuel-gauge","fg@","pmic","regulator","rpm","pmi8996","pinctrl","gpio")):return "power_gpio"
    if any(x in s for x in ("audio","tasha","wcd9335","mi2s","sound")):return "audio"
    return None
def selected_value(k,v,handles):
    if k in ("compatible","status","model","qcom,mdss-dsi-panel-name","qcom,mdss-dsi-panel-type"):
        return strings(v)
    if k=="reg" or k in ("qcom,mdss-dsi-panel-width","qcom,mdss-dsi-panel-height","qcom,mdss-dsi-panel-framerate","qcom,mdss-dsi-panel-bpp","qcom,board-id","qcom,msm-id"):
        return cells(v)
    if k in ("dac,power-gpio","dac,reset-gpio","dac,hph-sw","dac,ear-dbg") or k.endswith(("-gpio","-gpios")):
        c=cells(v)
        return {"controller":handles.get(c[0],"UNRESOLVED"),"arguments":c[1:]} if c else {"bytes":len(v)}
    if k=="lge,skip-auto-mute":return {"present":True,"cells":cells(v)}
    return None
def candidate_report(folder,dtc=None,dtc_lib=None,dts_dir=None):
    meta=load(folder/"boot-analysis/4.boot-dtb.json")
    by={}
    for c in meta["candidates"]:
        p=folder/"boot-analysis/4.boot-dtbs"/f"{c['offset']:08x}-{c['sha256']}.dtb"
        raw=p.read_bytes()
        if sha(raw)!=c["sha256"]:raise ValueError("DTB digest mismatch")
        nodes=load_fdt(raw);root=nodes["/"];key=tuple(cells(root.get("qcom,msm-id",b"")))+tuple(cells(root.get("qcom,board-id",b"")))
        if len(key)!=4:raise ValueError("unsupported multi-ID board key")
        if key in by:raise ValueError("ambiguous board key")
        handles={}
        for path,props in nodes.items():
            for name in ("phandle","linux,phandle"):
                q=cells(props.get(name,b""))
                if len(q)==1:handles[q[0]]=path
        cats=collections.Counter();facts={};properties={};property_categories={}
        for path,props in nodes.items():
            cat=node_category(path,props)
            if not cat:continue
            cats[cat]+=1
            selected={}
            for k,v in props.items():
                if k in ("phandle","linux,phandle"):continue
                value=selected_value(k,v,handles)
                property_categories[path+"/"+k]=cat
                properties[path+"/"+k]=sha(json.dumps(value,sort_keys=True).encode()) if value is not None else sha(v)
                if value is not None and (cat in ("dac","display","touch_display","touch") or k=="status"):
                    selected[k]=value
            if selected and cat in ("dac","display","touch_display","touch"):facts[path]={"category":cat,"values":selected}
        dtc_result=None
        if dtc:
            env=os.environ.copy()
            if dtc_lib:env["LD_LIBRARY_PATH"]=str(dtc_lib)
            out=dts_dir/(p.stem+".dts")
            proc=subprocess.run([str(dtc),"-I","dtb","-O","dts","-o",str(out),str(p)],capture_output=True,text=True,env=env)
            (dts_dir/(p.stem+".log")).write_text(proc.stderr)
            dtc_result={"exit":proc.returncode,"warning_lines":len(proc.stderr.splitlines()),"dts_sha256":filehash(out) if proc.returncode==0 else None}
        by[key]={"sha256":c["sha256"],"offset":c["offset"],"root":c["root"],"category_counts":dict(cats),"facts":facts,"properties":properties,"property_categories":property_categories,"dtc":dtc_result}
    return by
def extract_sections(folder,dest):
    dest.mkdir(exist_ok=False)
    info=load(folder/"boot-analysis/boot-inventory.json")
    results={}
    for stem in ("4.boot","4.recovery","0.laf"):
        ent=info["images"].get(stem)
        if not ent or "sections" not in ent:continue
        root=dest/stem;root.mkdir()
        image=folder/"extracted"/(stem+".img")
        row={"page_size":ent.get("page_size"),"sections":{}}
        with image.open("rb") as f:
            for k in ("kernel","ramdisk"):
                sec=ent["sections"][k];f.seek(sec["offset"]);v=f.read(sec["bytes"])
                if len(v)!=sec["bytes"]:raise ValueError("truncated section")
                (root/(k+".bin")).write_bytes(v)
                row["sections"][k]={"sha256":sha(v),"bytes":len(v)}
        # Gzip and legacy LZ4 support. Use carved FDT offset to bound compressed kernel.
        kernel=(root/"kernel.bin").read_bytes();dtbmeta=load(folder/"boot-analysis"/(stem+"-dtb.json"))
        first=min((x["offset"] for x in dtbmeta["candidates"]),default=ent["sections"]["kernel"]["offset"]+len(kernel))-ent["sections"]["kernel"]["offset"]
        if not 0<first<=len(kernel):raise ValueError("bad kernel FDT boundary")
        try:
            if kernel.startswith(b"\x02\x21\x4c\x18"):
                lib=ctypes.CDLL(ctypes.util.find_library("lz4") or "liblz4.so.1")
                func=lib.LZ4_decompress_safe;func.argtypes=[ctypes.c_void_p,ctypes.c_void_p,ctypes.c_int,ctypes.c_int];func.restype=ctypes.c_int
                offset=4;raw=bytearray();maxblock=8*1024**2
                while offset+4<=first:
                    size=struct.unpack_from("<I",kernel,offset)[0]
                    if size==0:offset+=4;break
                    if size>maxblock+65536 or offset+4+size>first:break
                    inp=ctypes.create_string_buffer(kernel[offset+4:offset+4+size]);out=ctypes.create_string_buffer(maxblock)
                    n=func(inp,out,size,maxblock)
                    if n<=0:raise ValueError("LZ4 failure")
                    raw.extend(out.raw[:n]);offset+=4+size
                    if len(raw)>128*1024**2:raise ValueError("kernel expansion bound")
                if len(raw)<1024**2 or not (not any(kernel[offset:first]) or (first-offset==4 and struct.unpack_from("<I",kernel,offset)[0]==len(raw))):raise ValueError("unexpected LZ4 tail")
                raw=bytes(raw);compression="LZ4 legacy"
            elif kernel.startswith(b"\x1f\x8b"):
                dec=zlib.decompressobj(31);raw=dec.decompress(kernel[:first],128*1024**2)
                if not dec.eof or dec.unconsumed_tail:raise ValueError("gzip kernel bound")
                compression="gzip"
            elif kernel[56:60]==b"ARM\x64":raw=kernel[:first];compression="raw arm64"
            else:raise ValueError("unknown kernel compression")
            (root/"kernel-uncompressed.bin").write_bytes(raw)
            m=re.search(rb"Linux version ([^\x00\s]{1,120})",raw)
            row["kernel"]={"compression":compression,"bytes":len(raw),"sha256":sha(raw),"version":m.group(1).decode() if m else None}
            i=raw.find(b"IKCFG_ST");j=raw.find(b"IKCFG_ED",i+8) if i>=0 else -1
            row["kernel"]["ikconfig_status"]="NOT_FOUND"
            if j>i>=0:
                row["kernel"]["ikconfig_status"]="EXTRACTED"
                cfg=gzip.decompress(raw[i+8:j]);(root/"kernel-config.txt").write_bytes(cfg)
                row["kernel"]["ikconfig_sha256"]=sha(cfg)
        except (ValueError,OSError,zlib.error) as e:row["kernel"]={"status":"BLOCKED","reason":str(e)}
        # Parse newc CPIO without creating symlinks or extracting arbitrary paths.
        r=(root/"ramdisk.bin").read_bytes()
        try:
            if r.startswith(b"\x1f\x8b"):
                de=zlib.decompressobj(31);cp=de.decompress(r,128*1024**2)
                if not de.eof or de.unconsumed_tail:raise ValueError("ramdisk bound")
            elif r[:6] in (b"070701",b"070702"):cp=r
            else:raise ValueError("unsupported ramdisk compression")
            (root/"ramdisk.cpio").write_bytes(cp)
            p=0;entries=[];selected=root/"ramdisk-selected";selected.mkdir();trailer=False
            while p+110<=len(cp):
                h=cp[p:p+110]
                if h[:6] not in (b"070701",b"070702"):raise ValueError("bad cpio magic")
                fields=[int(h[i:i+8],16) for i in range(6,110,8)];mode,size,ns=fields[1],fields[6],fields[11]
                if not 0<ns<=4096:raise ValueError("invalid cpio name")
                end=p+110+ns;name=cp[p+110:end-1].decode("utf-8","replace");start=(end+3)&~3;stop=start+size
                if stop>len(cp) or cp[end-1]!=0:raise ValueError("cpio bounds")
                if name=="TRAILER!!!":trailer=True;break
                data=cp[start:stop];p=(stop+3)&~3
                entries.append({"path":name,"mode":mode,"bytes":size,"sha256":sha(data) if stat.S_ISREG(mode) else None})
                if stat.S_ISREG(mode) and re.fullmatch(r"(?:init[.A-Za-z0-9_-]*\.rc|fstab[.A-Za-z0-9_-]*|default\.prop|ueventd[.A-Za-z0-9_-]*\.rc)",name):
                    (selected/name).write_bytes(data)
            if not trailer:raise ValueError("missing trailer")
            save(root/"ramdisk-inventory.json",entries)
            row["ramdisk"]={"sha256":sha(cp),"entries":len(entries),"selected":sorted(x.name for x in selected.iterdir())}
        except (ValueError,OSError,zlib.error) as e:row["ramdisk"]={"status":"BLOCKED","reason":str(e)}
        results[stem]=row
    save(dest/"sections.json",results);return results
def config(p):
    if not p.is_file():return {}
    r={}
    for line in p.read_text(errors="replace").splitlines():
        m=re.fullmatch(r"(CONFIG_[A-Za-z0-9_]+)=(.*)",line)
        n=re.fullmatch(r"# (CONFIG_[A-Za-z0-9_]+) is not set",line)
        if m:r[m[1]]=m[2]
        if n:r[n[1]]="n"
    return r
def compare(old,new,out,dtc=None,dtc_lib=None):
    out.mkdir(parents=True,exist_ok=False)
    a=load(old/"firmware-public-inventory.json");b=load(new/"firmware-public-inventory.json")
    def indexed(data):return {(x["lun"],x["partition"]):x for x in data["images"]}
    aa,bb=indexed(a),indexed(b);parts=[]
    for key in sorted(aa.keys()|bb.keys()):
        x,y=aa.get(key),bb.get(key)
        def ext(d):return {k:d[k] for k in ("file","bytes","sha256","gpt_capacity","oversized_padding","payload_verified") if k in d} if d else None
        def chunks(d):return [(z["start_sector"],z["raw_bytes"],z["payload_sha256"]) for z in d["chunks"] if (z["lun"],z["partition"])==key]
        parts.append({"lun":key[0],"partition":key[1],"old":ext(x),"new":ext(y),"image_status":"SAME" if x and y and x["sha256"]==y["sha256"] else "CHANGED" if x and y else "ADDED" if y else "REMOVED","payload_chunks_equal":chunks(a)==chunks(b) if x and y else None})
    def gpt(d):return {(int(k),x["name"]):(x["start_lba"],x["end_lba"],x["bytes"]) for k,g in d["gpts"].items() for x in g["partitions"]}
    ga,gb=gpt(a),gpt(b)
    gpd=[{"lun":k[0],"partition":k[1],"old":ga.get(k),"new":gb.get(k)} for k in sorted(ga.keys()|gb.keys()) if ga.get(k)!=gb.get(k)]
    dts=out/"dts";dts.mkdir()
    ca=candidate_report(old);cb=candidate_report(new,dtc,dtc_lib,dts)
    dt=[]
    for key in sorted(ca.keys()|cb.keys()):
        x,y=ca.get(key),cb.get(key)
        def short(t):return {k:v for k,v in t.items() if k not in ("properties","facts","property_categories")} if t else None
        r={"key_msm_then_board":key,"old":short(x),"new":short(y),"selection":"NOT_ESTABLISHED"}
        if x and y:
            d=diff_map(x["properties"],y["properties"]);r["property_counts"]={k:len(v) for k,v in d.items()}
            r["property_changes"]={k:v for k,v in d.items() if k!="same"}
            r["property_change_categories"]={status:dict(collections.Counter(y["property_categories"].get(p,x["property_categories"].get(p)) for p in items)) for status,items in d.items()}
            r["property_change_hashes"]=[{"path":p,"category":y["property_categories"].get(p,x["property_categories"].get(p)),"old":x["properties"].get(p),"new":y["properties"].get(p)} for p in sorted(set(d["changed"]+d["added"]+d["removed"]))]
            r["selected_hardware_differences"]=[{"node":p,"old":x["facts"].get(p),"new":y["facts"].get(p)} for p in sorted(x["facts"].keys()|y["facts"].keys()) if x["facts"].get(p)!=y["facts"].get(p)]
            r["dac_nodes"]={"old":{k:v for k,v in x["facts"].items() if v["category"]=="dac"},"new":{k:v for k,v in y["facts"].items() if v["category"]=="dac"}}
        dt.append(r)
    sections=extract_sections(new,out/"boot-sections")
    oldcfg=config(old/"boot-analysis/4.boot-sections/kernel-config.txt");newcfg=config(out/"boot-sections/4.boot/kernel-config.txt")
    cfd=diff_map(oldcfg,newcfg) if oldcfg and newcfg else None
    oldk=load(old/"boot-analysis/4.boot-sections/kernel-decompression.json")
    relevant=re.compile(r"ANNA|ES9218|SW49407|TOUCH|DISPLAY|MDSS|WCD|SND_SOC|WLAN|THERMAL|CHARG|BATTERY|REGULATOR|CPU_FREQ|CPU_IDLE|SUSPEND|WAKELOCK|PMIC|PINCTRL")
    r={"schema_version":1,"partition_images":parts,"partition_status_counts":dict(collections.Counter(x["image_status"] for x in parts)),"gpt_geometry_changes":gpd,"gpt_entry_counts":[len(ga),len(gb)],"dtb_comparison":dt,"old_kernel":{"version":oldk["kernel_version"].split(" (")[0],"sha256":oldk["sha256"],"config_sha256":oldk["config_sha256"]},"new_boot_sections":sections,"ikconfig_diff":{"status":"STATIC_VERIFIED" if cfd is not None else "BLOCKED_MISSING_CONFIG","counts":{k:len(v) for k,v in cfd.items()} if cfd is not None else None,"changes":[{"key":k,"old":oldcfg.get(k),"new":newcfg.get(k)} for k in sorted(oldcfg.keys()|newcfg.keys()) if oldcfg.get(k)!=newcfg.get(k)] if cfd is not None else [],"old_hardware_config":{k:v for k,v in oldcfg.items() if relevant.search(k)},"note":"Absence of IKCONFIG does not imply any option was removed."},"notes":["Image hashes include extractor padding; payload chunk equality checks decoded extents, not unwritten gaps.","FDT property diff is raw byte hash except selected values normalized; phandle renumbering can appear as changes. Board selection not established.","No manufacturer authentication or flash authorization."]}
    save(out/"boot-diff.json",r)
    print(json.dumps({"partitions":r["partition_status_counts"],"gpt_changes":len(gpd),"dtbs":len(dt),"kernel":sections.get("4.boot",{}).get("kernel"),"ikconfig":r["ikconfig_diff"]["counts"],"dtc_pass":sum(x["new"] and x["new"]["dtc"] and x["new"]["dtc"]["exit"]==0 for x in dt)}),flush=True)
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("old",type=pathlib.Path);p.add_argument("new",type=pathlib.Path);p.add_argument("out",type=pathlib.Path);p.add_argument("--dtc",type=pathlib.Path);p.add_argument("--dtc-lib",type=pathlib.Path);a=p.parse_args()
    compare(a.old,a.new,a.out,a.dtc,a.dtc_lib)
if __name__=="__main__":main()
