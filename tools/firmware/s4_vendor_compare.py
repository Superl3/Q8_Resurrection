#!/usr/bin/env python3
"""Offline stock filesystem, ELF dynamic dependency and audio comparison.
Inputs are local extracted trees and S1 evidence. Outputs contain facts/hashes only.
"""
import argparse,collections,hashlib,json,os,pathlib,re,stat,struct,subprocess,xml.etree.ElementTree as ET

def load(p):return json.loads(p.read_text(encoding="utf-8-sig"))
def save(p,x):p.write_text(json.dumps(x,indent=2,sort_keys=True)+"\n",encoding="utf-8")
def sha(b):return hashlib.sha256(b).hexdigest()
def filehash(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def elf_dynamic(path):
    # Section headers may be stripped; dynamic strings are addressed through PT_LOAD.
    with path.open("rb") as f:
        length=path.stat().st_size
        head=f.read(64)
        if len(head)<52 or head[:4]!=b"\x7fELF" or head[4] not in (1,2) or head[5] not in (1,2):raise ValueError("bad ELF header")
        bits=32 if head[4]==1 else 64;end="<" if head[5]==1 else ">"
        if bits==64:
            if len(head)<64:raise ValueError("short ELF64")
            h=struct.unpack_from(end+"HHIQQQIHHHHHH",head,16)
        else:h=struct.unpack_from(end+"HHIIIIIHHHHHH",head,16)
        typ,machine,_,entry,phoff,_,_,ehsize,phentsize,phnum,*_=h
        fmt=end+("IIQQQQQQ" if bits==64 else "IIIIIIII")
        sz=struct.calcsize(fmt)
        if phnum>8192 or (phnum and (phentsize<sz or phoff+phentsize*phnum>length)):raise ValueError("program header bounds")
        loads=[];dyn=[]
        for i in range(phnum):
            f.seek(phoff+i*phentsize);p=struct.unpack(fmt,f.read(sz))
            if bits==64:t,flags,off,va,pa,fs,ms,al=p
            else:t,off,va,pa,fs,ms,flags,al=p
            if fs and off+fs>length:raise ValueError("segment bounds")
            if t==1:loads.append((off,va,fs))
            if t==2:dyn.append((off,fs))
        result={"elf_bits":bits,"machine":machine,"elf_type":typ,"needed":[],"soname":None,"rpath":[],"runpath":[],"dynamic":bool(dyn)}
        if not dyn:return result
        if len(dyn)!=1:raise ValueError("multiple dynamic segments")
        off,fs=dyn[0];fmt=end+("qQ" if bits==64 else "iI");sz=struct.calcsize(fmt)
        if fs>16*1024**2 or fs%sz:raise ValueError("dynamic bounds")
        f.seek(off);d=f.read(fs);tags=collections.defaultdict(list);terminated=False
        for tag,val in struct.iter_unpack(fmt,d):
            if tag==0:terminated=True;break
            tags[tag].append(val)
        if not terminated:raise ValueError("unterminated dynamic segment")
        if not any(k in tags for k in (1,14,15,29)):return result
        if len(tags[5])!=1 or len(tags[10])!=1:raise ValueError("no dynamic string table")
        va,n=tags[5][0],tags[10][0]
        if not 0<n<=32*1024**2:raise ValueError("string table size")
        matches=[o+va-v for o,v,s in loads if v<=va and va+n<=v+s]
        if not matches or len(set(matches))!=1:raise ValueError("string table not file-backed")
        f.seek(matches[0]);table=f.read(n)
        def get(i):
            if not 0<=i<len(table):raise ValueError("string offset")
            j=table.find(b"\0",i)
            if j<0:raise ValueError("unterminated dynamic string")
            return table[i:j].decode("utf-8","replace")
        result.update(needed=[get(x) for x in tags[1]],soname=get(tags[14][0]) if tags[14] else None,rpath=[get(x) for x in tags[15]],runpath=[get(x) for x in tags[29]])
        return result
def locate(root,inv,row):
    if row.get("local_copy"):return root/row["local_copy"]
    p=pathlib.Path(inv["tree"])/row["path"]
    if p.is_symlink() or not p.is_file():raise ValueError("expected regular tree file")
    # Avoid following firmware symlink parents into the host.
    if pathlib.Path(inv["tree"]).resolve() not in p.resolve().parents:raise ValueError("tree escape")
    return p
def supplement(root,inv):
    # Preserve original extracted tree, use debugfs read-only for the known permission-limited files.
    errors=[];fixed=[]
    for e in inv["errors"]:
        n=e["path"]
        if n not in ("etc/fs_config_files","etc/fs_config_dirs","vendor/etc/fs_config_files","vendor/etc/fs_config_dirs"):
            errors.append(e);continue
        dst=root/"supplemental-system-files"/n.replace("/","__");dst.parent.mkdir(exist_ok=True)
        if not dst.exists():
            if '"' in str(dst):raise ValueError("unsafe dump target")
            p=subprocess.run(["debugfs","-R",f'dump /{n} "{dst}"',str(root/"extracted/0.system.img")],capture_output=True,text=True)
            (dst.parent/(dst.name+".log")).write_text(p.stdout+p.stderr)
            if p.returncode or not dst.is_file():errors.append(e);continue
            dst.chmod(0o600)
        row={"path":n,"type":"file","bytes":dst.stat().st_size,"sha256":filehash(dst),"local_copy":str(dst.relative_to(root))}
        fixed.append(row);inv["files"].append(row);inv["counts"]["file"]+=1
    inv["errors"]=errors;inv["files"].sort(key=lambda r:r["path"]);inv["status"]="BLOCKED" if errors else "STATIC_VERIFIED"
    return fixed
def category(n):
    l=n.lower();base=l.rsplit("/",1)[-1]
    if re.search(r"audio|mixer_paths|acdb|sound_trigger|qcomvoice|alsa|es9218|hifi",base) or "/acdbdata/" in l:return "audio"
    if re.search(r"adreno|a530|libegl|libgles|libgsl|libllvm|libopencl",base) or "/egl/" in l:return "gpu"
    if re.search(r"adsp|cdsp|slpi|fastrpc|adsprpc|dsp/",l):return "dsp"
    if re.search(r"wlan|wcnss|wifi|bluetooth|bt_vendor|qca|cnss",base):return "wifi_bt"
    if re.search(r"(?:^|[._-])(?:thermal|battery|charger|power|touch|sw49407|mdss|panel|display)(?:[._-]|$)",base):return "hardware"
    if base=="build.prop" or re.search(r"^(init.*\.rc|fstab.*|ueventd.*\.rc|manifest.*\.xml|compatibility_matrix.*\.xml|ld\.config.*|vndk.*)$",base):return "config"
    return None
def semantic_key(n):
    # Normalize only known vendor relocation (not basename-only matching).
    for prefix in ("system/vendor/","vendor/","system/"):
        if n.startswith(prefix):return n[len(prefix):]
    return n
def props(root,inv):
    allow={"ro.product.model","ro.product.device","ro.product.name","ro.build.version.release","ro.build.version.sdk","ro.build.version.security_patch","ro.build.fingerprint","ro.build.display.id","ro.lge.swversion","ro.board.platform","ro.product.cpu.abi","ro.product.cpu.abilist","ro.treble.enabled","ro.vndk.version","ro.vendor.build.version.sdk","persist.lge.hifiquaddac","persist.audio.hifi_dac","persist.audio.dmb_hifidac"}
    result={}
    for row in inv["files"]:
        if row["type"]!="file" or row["path"].rsplit("/",1)[-1]!="build.prop":continue
        p=locate(root,inv,row);items={}
        for line in p.read_text(errors="replace").splitlines():
            k,sep,v=line.partition("=")
            if sep and k in allow:items[k]=v
        if items:result[row["path"]]=items
    return result
def audio_semantic(raw):
    # Whitespace/comments are ignored, sibling order is retained. Values are hashed,
    # with only selected DAC routes/PCM capability identifiers surfaced.
    root=ET.fromstring(raw)
    nodes={};facts=[];counts=collections.Counter()
    def walk(node,path):
        key=(node.tag,node.attrib.get("name",""),node.attrib.get("tagName",""))
        ident=node.tag+(":"+key[1] if key[1] else ":"+key[2] if key[2] else "")
        counts[node.tag]+=1
        a=sorted(node.attrib.items())
        children=[(child.tag,child.attrib.get("name",""),child.attrib.get("tagName","")) for child in node]
        nodes[path]=sha(json.dumps([node.tag,a,(node.text or "").strip(),children],ensure_ascii=True).encode())
        search=" ".join([node.tag,*node.attrib.keys(),*node.attrib.values()])
        if re.search(r"(?i)es9218|hifi.dac|hifi.quad|SEC_MI2S_RX|tert-mi2s|AUDIO_OUTPUT_FLAG_DIRECT|96000|192000",search):
            facts.append({"path":path,"attrs":{k:v for k,v in a if k in ("name","tagName","format","samplingRates","channelMasks","flags","type","role","backend","interface","id")}})
        seen=collections.Counter()
        for child in node:
            ck=(child.tag,child.attrib.get("name",""),child.attrib.get("tagName",""));seen[ck]+=1
            n=child.tag+(":"+ck[1] if ck[1] else ":"+ck[2] if ck[2] else "")
            walk(child,path+"/"+n+"["+str(seen[ck])+"]")
    walk(root,"/"+root.tag)
    return {"root":root.tag,"canonical_sha256":sha(json.dumps(sorted(nodes.items()),ensure_ascii=True).encode()),"nodes":nodes,"facts":facts,"counts":dict(counts)}
def xml_comparison(a,b):
    aa,bb=a["nodes"],b["nodes"]
    return {"semantic_equal":a["canonical_sha256"]==b["canonical_sha256"],"same_nodes":sum(aa[k]==bb[k] for k in aa.keys()&bb.keys()),"changed_nodes":sorted(k for k in aa.keys()&bb.keys() if aa[k]!=bb[k]),"added_nodes":sorted(bb.keys()-aa.keys()),"removed_nodes":sorted(aa.keys()-bb.keys()),"old_sha256":a["canonical_sha256"],"new_sha256":b["canonical_sha256"]}
def compare(old,new,out,s1):
    out.mkdir(parents=True,exist_ok=True)
    ia=load(old/"system-file-inventory.json");ib=load(new/"system-file-inventory.json")
    fixes=supplement(new,ib)
    # The original S3/S4 reproduction reports are immutable; updated inventory is separate.
    save(out/"system-file-inventory-complete.json",ib)
    (out/"SYSTEM_SHA256SUMS").write_text("".join(r["sha256"]+"  "+r["path"]+"\n" for r in ib["files"] if r["type"]=="file"))
    aa={r["path"]:r for r in ia["files"] if r["type"]=="file"};bb={r["path"]:r for r in ib["files"] if r["type"]=="file"}
    def short(r):return {k:r[k] for k in ("path","bytes","sha256","elf_class","elf_machine") if k in r} if r else None
    pairs=[];removed=set(aa)-set(bb);added=set(bb)-set(aa)
    for p in sorted(aa.keys()&bb.keys()):pairs.append((p,p,"SAME" if aa[p]["sha256"]==bb[p]["sha256"] else "CHANGED"))
    # Match relocations only if canonical vendor path is unique on both sides.
    akey=collections.defaultdict(list);bkey=collections.defaultdict(list)
    for n in removed:akey[semantic_key(n)].append(n)
    for n in added:bkey[semantic_key(n)].append(n)
    for k in sorted(akey.keys()&bkey.keys()):
        if len(akey[k])==len(bkey[k])==1:
            x,y=akey[k][0],bkey[k][0]
            pairs.append((x,y,"RELOCATED_SAME" if aa[x]["sha256"]==bb[y]["sha256"] else "RELOCATED_CHANGED"));removed.remove(x);added.remove(y)
    # Exact digest moves in otherwise unmatched paths (unambiguous only).
    ah=collections.defaultdict(list);bh=collections.defaultdict(list)
    for n in removed:ah[aa[n]["sha256"]].append(n)
    for n in added:bh[bb[n]["sha256"]].append(n)
    for h in sorted(ah.keys()&bh.keys()):
        if len(ah[h])==len(bh[h])==1:
            x,y=ah[h][0],bh[h][0];pairs.append((x,y,"MOVED_SAME"));removed.remove(x);added.remove(y)
    pairs.extend((x,None,"REMOVED") for x in sorted(removed));pairs.extend((None,y,"ADDED") for y in sorted(added))
    dynamic={};failures={}
    for label,root,inv,files in (("old",old,ia,aa),("new",new,ib,bb)):
        dyn={};errors=[]
        for n,row in files.items():
            if "elf_class" not in row:continue
            try:dyn[n]=elf_dynamic(locate(root,inv,row))
            except (OSError,ValueError,struct.error) as e:errors.append({"path":n,"reason":str(e)})
        dynamic[label]=dyn;failures[label]=errors
        print("ELF",label,len(dyn),"ERRORS",len(errors),flush=True)
    # Candidate name availability by ELF class and machine, not linker namespace or symbol resolution.
    availability={}
    for label in ("old","new"):
        q=collections.defaultdict(set)
        for name,r in dynamic[label].items():
            for key in (pathlib.PurePosixPath(name).name,r.get("soname")):
                if key:q[(r["elf_bits"],r["machine"],key)].add(name)
        availability[label]=q
    diffs=[];aud=[];groups=collections.defaultdict(collections.Counter);elf_change=collections.Counter()
    for a,b,status in pairs:
        ar,br=aa.get(a),bb.get(b);cat=category(b or a);r={"old":short(ar),"new":short(br),"status":status,"category":cat}
        if cat:groups[cat][status]+=1
        ad,bd=dynamic["old"].get(a),dynamic["new"].get(b)
        if ad or bd:
            r["elf"]={"old":ad,"new":bd}
            if ad and bd:
                d1=set(ad["needed"]);d2=set(bd["needed"])
                r["elf"]["needed_added"]=sorted(d2-d1);r["elf"]["needed_removed"]=sorted(d1-d2)
                if d1!=d2:elf_change["needed_set_changed"]+=1
                if (ad["elf_bits"],ad["machine"])!=(bd["elf_bits"],bd["machine"]):elf_change["abi_changed"]+=1
            for label,entry in (("old",ad),("new",bd)):
                if entry:r["elf"][label+"_needed_no_same_abi_filename_or_soname"]=sorted(n for n in set(entry["needed"]) if not availability[label].get((entry["elf_bits"],entry["machine"],n)))
        if cat=="audio":
            q={"old":short(ar),"new":short(br),"status":status}
            if ad or bd:q["elf"]=r["elf"]
            if a and b and a.endswith(".xml") and b.endswith(".xml"):
                try:
                    sa=audio_semantic(locate(old,ia,ar).read_bytes());sb=audio_semantic(locate(new,ib,br).read_bytes())
                    q["xml"]=xml_comparison(sa,sb);q["old_dac_facts"]=sa["facts"];q["new_dac_facts"]=sb["facts"]
                except (ET.ParseError,OSError,ValueError) as e:q["xml"]={"status":"BLOCKED","reason":str(e)}
            if b and s1 and b.endswith(".xml") and pathlib.PurePosixPath(b).parent.as_posix()=="vendor/etc":
                base=pathlib.PurePosixPath(b).name
                log=s1/("audio__vendor_"+base+".txt")
                if log.is_file():
                    try:
                        raw=log.read_bytes().split(b"--- STDERR ---")[0]
                        live=audio_semantic(raw.strip())
                        current=audio_semantic(locate(new,ib,br).read_bytes())
                        q["stock20j_xml"]=xml_comparison(current,live)
                        q["stock20j_log_sha256"]=filehash(log)
                    except (ET.ParseError,OSError,ValueError) as e:q["stock20j_xml"]={"status":"BLOCKED","reason":str(e)}
            aud.append(q)
        # Keep full changed file/hash inventory locally and in curated metadata report.
        diffs.append(r)
    syms=[]
    for label,inv in (("old",ia),("new",ib)):
        v=[r for r in inv["files"] if r["type"]=="file" and r["path"].startswith("vendor/")]
        syms.append({"version":label,"vendor_regular_files":len(v),"vendor_elf_by_abi":dict(collections.Counter(str((r.get("elf_class"),r.get("elf_machine"))) for r in v if "elf_class" in r)),"vendor_top_level":dict(collections.Counter(r["path"].split("/")[1] for r in v))})
    links=[]
    la={r["path"]:r for r in ia["files"] if r["type"]=="symlink"};lb={r["path"]:r for r in ib["files"] if r["type"]=="symlink"}
    for n in sorted(la.keys()|lb.keys()):
        x,y=la.get(n),lb.get(n)
        def linkhash(r):return sha(r["target"].encode()) if r else None
        links.append({"path":n,"old_target_sha256":linkhash(x),"new_target_sha256":linkhash(y),"status":"SAME" if x and y and linkhash(x)==linkhash(y) else "CHANGED" if x and y else "ADDED" if y else "REMOVED"})
    result={"symlink_diff":links,"symlink_status_counts":dict(collections.Counter(x["status"] for x in links)),"schema_version":1,"old_counts":ia["counts"],"new_counts":ib["counts"],"new_unreadable":ib["errors"],"supplemented":[short(x) for x in fixes],"file_status_counts":dict(collections.Counter(r["status"] for r in diffs)),"category_counts":{k:dict(v) for k,v in groups.items()},"vendor_layout":syms,"elf_parsed":{k:len(v) for k,v in dynamic.items()},"elf_failures":failures,"elf_change_counts":dict(elf_change),"properties":{"old":props(old,ia),"new":props(new,ib)},"audio":aud,"files":diffs,"notes":["Filename/SONAME availability is a necessary hint, not linker-namespace resolution or symbol ABI verification.","XML semantic hash ignores whitespace and comments, preserves repeated sibling identity/order; stock S1 log is normalized text, not original byte hash.","Only uniquely matched vendor moves and digest moves are inferred. All other names remain additions/removals.","Firmware copies not published; full path/hash inventory contains metadata only."]}
    save(out/"vendor-diff.json",result)
    print(json.dumps({k:result[k] for k in ("old_counts","new_counts","new_unreadable","file_status_counts","category_counts","vendor_layout","elf_parsed","elf_change_counts","properties")}),flush=True)
    print("ELF_ERRORS",json.dumps({k:len(v) for k,v in failures.items()}),flush=True)
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("old",type=pathlib.Path);p.add_argument("new",type=pathlib.Path);p.add_argument("out",type=pathlib.Path);p.add_argument("--s1",type=pathlib.Path);a=p.parse_args();compare(a.old,a.new,a.out,a.s1)
if __name__=="__main__":main()
