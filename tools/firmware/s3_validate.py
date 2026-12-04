import argparse, pathlib, json, hashlib, zlib, struct, subprocess, sys, collections, re
if not __debug__:
    raise SystemExit("Verifier requires normal Python, not -O")
p=argparse.ArgumentParser(description="Offline KDZ V3 / DZ 2.1 zlib verifier; no device access")
p.add_argument("kdz",type=pathlib.Path)
p.add_argument("extracted",type=pathlib.Path)
p.add_argument("report",type=pathlib.Path)
p.add_argument("--sha256",required=True)
a=p.parse_args()
a.report.mkdir(parents=True,exist_ok=True)
def sha(f):
    with f.open("rb") as h:return hashlib.file_digest(h,"sha256").hexdigest()
def dump(n,x): (a.report/n).write_text(json.dumps(x,indent=2,sort_keys=True)+"\n",encoding="utf-8")
assert sha(a.kdz)==a.sha256
rows=[]; gpts={}; chunks=[]; failures=[]
with a.kdz.open("rb") as f:
    hdr=f.read(1320); assert struct.unpack_from("<II",hdr)==(1320,0x25223824)
    rec=[]
    for off in (8,280,553,825):
        name,n,o=struct.unpack_from("<256sQQ",hdr,off)
        name=name.split(b"\0")[0].decode("ascii")
        if name:
            assert re.fullmatch(r"[A-Za-z0-9_.-]+",name) and n>0 and o>=1320 and o+n<=a.kdz.stat().st_size
            rec.append({"name":name,"size":n,"offset":o})
    ordered=sorted(rec,key=lambda x:x["offset"])
    assert all(x["offset"]+x["size"]<=y["offset"] for x,y in zip(ordered,ordered[1:]))
    dz,= [x for x in rec if x["name"].endswith(".dz")]
    f.seek(dz["offset"]); d=f.read(512)
    assert struct.unpack_from("<IIII",d)==(0x74189632,2,1,0)
    assert d[213:222]==b"\x01"+b"\0"*8
    count=struct.unpack_from("<I",d,192)[0]
    assert 0<count<=10000
    hh=hashlib.md5(); dh=hashlib.md5(); ds=hashlib.sha256()
    dh.update(d[:222]+b"\xff"*16+d[238:]); ds.update(d)
    groups=collections.defaultdict(list)
    for i in range(count):
        b=f.read(512); assert len(b)==512
        hh.update(b);dh.update(b);ds.update(b)
        magic,pn,cn,raw,comp,md,*r=struct.unpack_from("<I32s64sII16s8I",b)
        assert magic==0x78951230
        pn=pn.split(b"\0")[0].decode("ascii"); cn=cn.split(b"\0")[0].decode("ascii")
        assert re.fullmatch(r"[A-Za-z0-9_.-]+",pn) and re.fullmatch(r"[A-Za-z0-9_.-]+",cn)
        assert 0<raw<=256*1024**2 and 0<comp<=256*1024**2 and f.tell()+comp<=dz["offset"]+dz["size"]
        start,span,lun,crc,uid,sparse,ubi,pstart=r
        assert sparse==ubi==0 and lun<32
        data=f.read(comp);dh.update(data);ds.update(data)
        dec=zlib.decompressobj()
        payload=dec.decompress(data,raw+1)
        assert dec.eof and not dec.unused_data and not dec.unconsumed_tail and len(payload)==raw
        raw_md=hashlib.md5(payload).digest(); raw_crc=zlib.crc32(payload)&0xffffffff
        comp_md=hashlib.md5(data).digest(); comp_crc=zlib.crc32(data)&0xffffffff
        key=(lun,pn)
        # Older DZ has absent part_start_sector; first chunk sector used by pinned extractor.
        groups[key].append(start)
        base=groups[key][0] if not pstart else pstart
        image=a.extracted/f"{lun}.{pn}.img"
        with image.open("rb") as im:
            im.seek((start-base)*4096)
            actual=im.read(raw)
        match=actual==payload
        if not match: failures.append(cn+": extracted payload differs")
        if raw_md!=md or raw_crc!=crc: failures.append(cn+": raw chunk integrity mismatch")
        chunks.append(dict(lun=lun,partition=pn,chunk=cn,start_sector=start,sector_count=span,raw_bytes=raw,compressed_bytes=comp,payload_sha256=hashlib.sha256(payload).hexdigest(),payload_matches=match,md5_matches_raw=md==raw_md,md5_matches_compressed=md==comp_md,crc_matches_raw=crc==raw_crc,crc_matches_compressed=crc==comp_crc,base_sector=base))
        if i%20==0: print("CHUNKS",i+1,"/",count,flush=True)
    assert f.tell()==dz["offset"]+dz["size"]
    header_match=hh.digest()==d[196:212]
    data_match=dh.digest()==d[222:238]
    assert header_match
    if d[222:238]!=b"\xff"*16 and not data_match: failures.append("DZ data hash mismatch")
    meta=dict(schema_version=1,kdz_sha256=a.sha256,kdz_header_version=3,dz_records=rec,dz_sha256=ds.hexdigest(),dz_header_hash_match=header_match,dz_data_hash_match=data_match,dz_version="2.1",model=d[16:48].split(b"\0")[0].decode(),build=d[48:176].split(b"\0")[0].decode(),compression="zlib",chunk_count=count,manufacturer_signature="NOT_VERIFIED")
# Verify GPT headers and partition entry arrays with independently established 4096 byte sectors.
for fp in sorted(a.extracted.glob("*.PrimaryGPT.img")):
    lun=int(fp.name.split(".")[0])
    with fp.open("rb") as h: h.seek(4096); b=h.read(4096)
    assert b[:8]==b"EFI PART"
    hs,hcrc=struct.unpack_from("<II",b,12)
    assert 92<=hs<=4096
    hb=bytearray(b[:hs]);hb[16:20]=bytes(4)
    assert zlib.crc32(hb)&0xffffffff==hcrc
    current,backup,first,last=struct.unpack_from("<QQQQ",b,24)
    elba,ec,esz,ecrc=struct.unpack_from("<QIII",b,72)
    assert current==1 and 0<ec<=4096 and 128<=esz<=1024 and ec*esz<4*1024**2
    with fp.open("rb") as h:h.seek(elba*4096); entries=h.read(ec*esz)
    assert len(entries)==ec*esz and zlib.crc32(entries)&0xffffffff==ecrc
    pp=[]
    for i in range(ec):
        e=entries[i*esz:(i+1)*esz]
        if not any(e[:16]):continue
        st,en=struct.unpack_from("<QQ",e,32); name=e[56:128].decode("utf-16-le").split("\0")[0]
        assert first<=st<=en<=last
        pp.append(dict(name=name,start_lba=st,end_lba=en,bytes=(en-st+1)*4096))
    pp.sort(key=lambda q:q["start_lba"])
    assert all(x["end_lba"]<y["start_lba"] for x,y in zip(pp,pp[1:]))
    # Backup GPT header is last sector of the extracted backup chunk.
    bp=a.extracted/f"{lun}.BackupGPT.img"
    backup_ok=False
    if bp.is_file():
        with bp.open("rb") as h:h.seek(-4096,2);bb=h.read(4096)
        if bb[:8]==b"EFI PART":
            bs,bc=struct.unpack_from("<II",bb,12); bh=bytearray(bb[:bs]);bh[16:20]=bytes(4)
            bc0,bp0,bf,bl=struct.unpack_from("<QQQQ",bb,24)
            belba,bec,besz,becrc=struct.unpack_from("<QIII",bb,72)
            origin=backup-(bp.stat().st_size//4096)+1
            if belba>=origin and bec==ec and besz==esz:
                with bp.open("rb") as h:h.seek((belba-origin)*4096);be=h.read(bec*besz)
                backup_ok=(92<=bs<=4096 and zlib.crc32(bh)&0xffffffff==bc and bc0==backup and bp0==1 and bf==first and bl==last and zlib.crc32(be)&0xffffffff==becrc and be==entries)
    if not backup_ok: failures.append(f"LUN {lun}: backup GPT mismatch")
    gpts[lun]=dict(primary_crc="MATCH",backup_crc_and_entries="MATCH" if backup_ok else "NOT_VERIFIED",sector_bytes=4096,partitions=pp)
    print("GPT",lun,len(pp),backup_ok,flush=True)
for f in sorted(a.extracted.glob("*.img")):
    lun,name,_=f.name.split(".",2);lun=int(lun)
    cap=next((x for x in gpts.get(lun,{}).get("partitions",[]) if x["name"]==name),None)
    c=[x for x in chunks if x["lun"]==lun and x["partition"]==name]
    extent_ok=bool(cap) and all(x["start_sector"]>=cap["start_lba"] and x["start_sector"]*4096+x["raw_bytes"]<=(cap["end_lba"]+1)*4096 for x in c)
    rows.append(dict(lun=lun,partition=name,file=f.name,bytes=f.stat().st_size,sha256=sha(f),gpt_capacity=cap["bytes"] if cap else None,payload_within_gpt=extent_ok if cap else None,oversized_padding=bool(cap and f.stat().st_size>cap["bytes"]),chunks=len(c),payload_verified=bool(c and all(x["payload_matches"] for x in c))))
for lun,g in gpts.items():
    for q in g["partitions"]: q["dz_payload_present"]=any(r["lun"]==lun and r["partition"]==q["name"] for r in rows)
if any(r["payload_within_gpt"] is False for r in rows): failures.append("payload exceeds GPT extent")
meta.update(partitions_with_images=len(rows),gpt_count=len(gpts),gpt_partition_count=sum(len(g["partitions"]) for g in gpts.values()),payload_matches=sum(x["payload_matches"] for x in chunks),chunk_md5_raw_matches=sum(x["md5_matches_raw"] for x in chunks),chunk_md5_compressed_matches=sum(x["md5_matches_compressed"] for x in chunks),chunk_crc_raw_matches=sum(x["crc_matches_raw"] for x in chunks),chunk_crc_compressed_matches=sum(x["crc_matches_compressed"] for x in chunks),failures=failures)
dump("firmware-public-inventory.json",dict(metadata=meta,gpts=gpts,images=rows,chunks=chunks))
(a.report/"SHA256SUMS").write_text("".join(x["sha256"]+"  extracted/"+x["file"]+"\n" for x in rows)+a.sha256+"  ../"+a.kdz.name+"\n")
print(json.dumps(meta),flush=True)
print("PADDED",[(r["file"],r["bytes"],r["gpt_capacity"],r["payload_within_gpt"]) for r in rows if r["oversized_padding"]],flush=True)
print("OUT_OF_BOUNDS",[(r["file"],r["payload_within_gpt"]) for r in rows if r["payload_within_gpt"] is False],flush=True)
sys.exit(2 if failures else 0)
