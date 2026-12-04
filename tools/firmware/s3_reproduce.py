#!/usr/bin/env python3
"""Repeat offline KDZ V3/DZ2.1 zlib evidence extraction; no device APIs."""
import argparse, collections, hashlib, json, os, pathlib, re, stat, struct, subprocess, sys, zipfile

A_SHA = "eb3d447bf01250745bcf48bc5ebb3a93e81628e6"
EXTRACTOR_SHA = "351ad212458fd1b9599f0dd9cb829b271275f7d4"

def digest(p, alg="sha256"):
    with p.open("rb") as f:
        return hashlib.file_digest(f, alg).hexdigest()

def run(args, log=None):
    print("RUN", *map(str,args), flush=True)
    if log:
        with log.open("x",encoding="utf-8") as f:
            subprocess.run([str(x) for x in args],stdout=f,stderr=subprocess.STDOUT,check=True)
    else:
        subprocess.run([str(x) for x in args],check=True)

def preflight(p, model, build):
    size=p.stat().st_size
    with p.open("rb") as f:
        h=f.read(1320)
        if len(h)!=1320 or struct.unpack_from("<II",h)!=(1320,0x25223824):
            raise ValueError("Unsupported KDZ format; inspect before extending")
        records=[]
        for offset in (8,280,553,825):
            n,z,o=struct.unpack_from("<256sQQ",h,offset)
            n=n.split(b"\0")[0].decode("ascii")
            if n:
                if not re.fullmatch(r"[A-Za-z0-9_.-]+",n) or not z or o<1320 or o+z>size:
                    raise ValueError("Unsafe KDZ record")
                records.append((o,z,n))
        records.sort()
        if any(x[0]+x[1]>y[0] for x,y in zip(records,records[1:])):
            raise ValueError("Overlapping records")
        dz=[x for x in records if x[2].endswith(".dz")]
        if len(dz)!=1: raise ValueError("Expected exactly one DZ")
        o,z,_=dz[0]
        f.seek(o);d=f.read(512)
        if len(d)!=512 or struct.unpack_from("<IIII",d)!=(0x74189632,2,1,0) or d[213:222]!=b"\x01"+b"\0"*8:
            raise ValueError("Unsupported DZ format/compression")
        if d[16:48].split(b"\0")[0].decode()!=model or d[48:176].split(b"\0")[0].decode()!=build:
            raise ValueError("Unexpected model/build")
        count=struct.unpack_from("<I",d,192)[0]
        if not 0<count<=10000: raise ValueError("Invalid chunk count")
        for _ in range(count):
            c=f.read(512)
            if len(c)!=512: raise ValueError("Truncated chunk")
            magic,pn,cn,raw,comp,_,*r=struct.unpack_from("<I32s64sII16s8I",c)
            names=[x.split(b"\0")[0].decode("ascii") for x in (pn,cn)]
            if magic!=0x78951230 or not all(re.fullmatch(r"[A-Za-z0-9_.-]+",x) and x not in (".","..") for x in names) or not 0<raw<=256*1024**2 or not 0<comp<=256*1024**2 or f.tell()+comp>o+z or r[2]>=32 or r[5] or r[6]:
                raise ValueError("Unsafe or unsupported chunk")
            f.seek(comp,1)
        if f.tell()!=o+z: raise ValueError("DZ bounds mismatch")
    return {"model":model,"build":build,"chunks":count,"format":"KDZ V3 / DZ 2.1 zlib"}

def system_inventory(image, dest, report):
    # Use Linux/WSL native filesystem destination to preserve symlinks. Never mount.
    dest.mkdir(parents=True,exist_ok=False)
    run(["debugfs","-R",f'rdump / "{dest}"',image],report/"system-rdump.log")
    rows=[];errors=[];counts=collections.Counter()
    for dp,ds,fs in os.walk(dest,followlinks=False):
        for n in ds+fs:
            p=pathlib.Path(dp)/n
            rel=p.relative_to(dest).as_posix()
            try:
                s=p.lstat()
                if stat.S_ISLNK(s.st_mode):
                    rows.append({"path":rel,"type":"symlink","target":os.readlink(p)});counts["symlink"]+=1
                elif stat.S_ISREG(s.st_mode):
                    with p.open("rb") as f: h=f.read(20)
                    row={"path":rel,"type":"file","bytes":s.st_size,"sha256":digest(p)}
                    if len(h)>=20 and h[:4]==b"\x7fELF" and h[5] in (1,2):
                        row.update(elf_class={1:"ELF32",2:"ELF64"}.get(h[4],"unknown"),elf_machine=int.from_bytes(h[18:20],"little" if h[5]==1 else "big"))
                        counts[row["elf_class"]]+=1
                    rows.append(row);counts["file"]+=1
                elif stat.S_ISDIR(s.st_mode): counts["directory"]+=1
                else: counts["special"]+=1
            except OSError as e:errors.append({"path":rel,"error":type(e).__name__})
    rows.sort(key=lambda x:x["path"])
    (report/"system-file-inventory.json").write_text(json.dumps({"schema_version":1,"tree":str(dest),"counts":dict(counts),"errors":errors,"files":rows,"status":"BLOCKED" if errors else "STATIC_VERIFIED","note":"Host tree metadata fidelity not verified; original image authoritative"},indent=2))
    (report/"SYSTEM_SHA256SUMS").write_text("".join(r["sha256"]+"  "+r["path"]+"\n" for r in rows if r["type"]=="file"))
    if errors: print("BLOCKED_SYSTEM_FILES",len(errors),flush=True)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("kdz",type=pathlib.Path);p.add_argument("out",type=pathlib.Path)
    p.add_argument("--sha256",required=True);p.add_argument("--md5",required=True)
    p.add_argument("--build",required=True);p.add_argument("--model",default="LGM-X800L",choices=["LGM-X800L"])
    p.add_argument("--extractor",type=pathlib.Path);p.add_argument("--a-tools",type=pathlib.Path)
    p.add_argument("--preflight-only",action="store_true")
    p.add_argument("--system-tree",type=pathlib.Path)
    a=p.parse_args()
    if not __debug__:p.error("Do not use Python -O")
    if not re.fullmatch(r"X800L[0-9]{2}[A-Za-z]",a.build):p.error("Invalid build label")
    k=a.kdz.resolve()
    if not k.is_file() or a.kdz.is_symlink():p.error("Expected local regular KDZ")
    if digest(k)!=a.sha256.lower() or digest(k,"md5")!=a.md5.lower():raise ValueError("Source hash mismatch")
    info=preflight(k,a.model,a.build)
    print(json.dumps(info),flush=True)
    if a.preflight_only:return
    if a.extractor is None or a.a_tools is None:p.error("Require extractor and A tools")
    ext=a.extractor.resolve();at=a.a_tools.resolve()
    if subprocess.check_output(["git","-C",str(at),"rev-parse","HEAD"],text=True).strip()!=A_SHA:
        raise ValueError("A tools checkout mismatch")
    if not ext.is_file():raise ValueError("Extractor missing")
    out=a.out.resolve()
    out.mkdir(parents=True,exist_ok=False)
    (out/"provenance.json").write_text(json.dumps(dict(info,source_sha256=a.sha256,source_md5=a.md5,a_tools_commit=A_SHA,expected_extractor_source=EXTRACTOR_SHA,extractor_binary_sha256=digest(ext),extractor_source_note="Caller must build from pinned source; binary hash recorded, source-to-binary proof not performed",signature="NOT_VERIFIED"),indent=2))
    images=out/"extracted"
    run([ext,"extract",k,"-d",images],out/"extractor.log")
    run([sys.executable,pathlib.Path(__file__).with_name("s3_validate.py"),k,images,out,"--sha256",a.sha256],out/"validation.log")
    boot=out/"boot-analysis";boot.mkdir()
    run([sys.executable,at/"tools/boot-analysis/inspect_images.py","inventory",images,"--model","X800L","--build",a.build],boot/"boot-inventory.json")
    for stem in ("4.boot","4.recovery","0.laf"):
        image=images/(stem+".img")
        if image.is_file(): run([sys.executable,at/"tools/boot-analysis/scan_dtb.py",image,"--extract-dir",boot/(stem+"-dtbs")],boot/(stem+"-dtb.json"))
    if a.system_tree:
        system_inventory(images/"0.system.img",a.system_tree.resolve(),out)
    manifest=out/"S3_SHA256SUMS"
    with manifest.open("x") as f:
        for q in sorted(out.rglob("*")):
            if q!=manifest and q.is_file() and not q.is_symlink():
                f.write(digest(q)+"  "+q.relative_to(out).as_posix()+"\n")
    print("LOCAL_EVIDENCE_READY",out,flush=True)

if __name__=="__main__":main()
