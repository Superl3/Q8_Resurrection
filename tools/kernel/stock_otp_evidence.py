#!/usr/bin/env python3
"""Read-only, hash-pinned X800L20a charging-policy evidence extractor.

No firmware bytes are emitted. The expected source table is GPL-derived
from the pinned historical V1.8 reference, not from a guessed set of limits.
Requires Linux liblz4; the exact stock boot image is supplied locally.
"""
import argparse
import ctypes
import hashlib
import json
from pathlib import Path
import struct

BOOT_SHA = "96e3cd1c8dcb62bddcc9ef620d74a0252b0b060d2fe4d20424a4af8a93a3e65a"
PAYLOAD_SHA = "3dcc4bcf9f55c0665c0dd03bbb02a56813c4b48a69e9fccd1fc806ae372c1842"
IMAGE_SHA = "09bddf950eaaa593fc65604376aa6d28e4aa980e57f90d1a7a77aeef40e77596"
BLOCK = 8 * 1024 * 1024
LEGACY_MAGIC = bytes.fromhex("02214c18")
FDT_MAGIC = bytes.fromhex("d00dfeed")
# Exact tested alternatives from the historical source.
TABLES = {
    "v18_kr": [-101,-50,430,450,520,550,2147483647],
    "v18_sprint": [-51,-20,420,450,500,530,2147483647],
    "basic_kr": [0,30,100,120,430,450,520,550,2147483647],
    "basic_sprint": [0,30,100,130,420,450,500,530,2147483647],
}
LOG = b"LGE charging scenario : state %d -> %d(%d-%d), temp=%d, volt=%d, BTM=%d, charger=%d, cur_set=%d/%d, chg_cur = %d\n"


def sha(b):
    return hashlib.sha256(b).hexdigest()


def table(bounds):
    lo = -(2**31)
    result = []
    for index, hi in enumerate(bounds):
        result.append(struct.pack("<iii", lo, hi, index))
        lo = hi + 1
    return b"".join(result)


def decompress(payload):
    if payload[:4] != LEGACY_MAGIC:
        raise ValueError("not a legacy LZ4 kernel")
    lib = ctypes.CDLL("liblz4.so.1")
    dec = lib.LZ4_decompress_safe
    dec.argtypes = [ctypes.c_void_p,ctypes.c_void_p,ctypes.c_int,ctypes.c_int]
    dec.restype = ctypes.c_int
    buf = ctypes.create_string_buffer(BLOCK)
    pos, chunks, total = 4, [], 0
    # Stock legacy Image.lz4 contains a little-endian uncompressed-size
    # trailer immediately before the first appended FDT.
    while pos+8 <= len(payload):
        n = struct.unpack_from("<I",payload,pos)[0]
        if n == total and payload[pos+4:pos+8] == FDT_MAGIC:
            break
        if not 0<n<=BLOCK+BLOCK//255+16 or pos+4+n>len(payload):
            raise ValueError("invalid LZ4 block or missing size/FDT trailer")
        got = dec(payload[pos+4:pos+4+n],buf,n,BLOCK)
        if got <= 0:
            raise ValueError("LZ4 block decompression failed")
        chunks.append(buf.raw[:got])
        total += got
        if total > 128*1024*1024:
            raise ValueError("kernel exceeds size limit")
        pos += 4+n
    else:
        raise ValueError("missing size/FDT trailer")
    image = b"".join(chunks)
    if image[0x38:0x3c]!=b"ARM\x64":
        raise ValueError("invalid ARM64 Image header")
    return image, pos


def inspect_boot(data):
    if sha(data)!=BOOT_SHA or data[:8]!=b"ANDROID!":
        raise ValueError("boot hash/header mismatch; only exact X800L20a accepted")
    size,addr,rs,ra,ss,sa,tags,page=struct.unpack_from("<8I",data,8)
    if page not in (2048,4096,8192,16384) or page+size>len(data):
        raise ValueError("invalid boot image geometry")
    payload=data[page:page+size]
    if sha(payload)!=PAYLOAD_SHA:
        raise ValueError("kernel payload hash mismatch")
    image,pos=decompress(payload)
    if sha(image)!=IMAGE_SHA:
        raise ValueError("decompressed kernel hash mismatch")
    hits={}
    for name,bounds in TABLES.items():
        b=table(bounds); hits[name]={"offset":image.find(b),"count":image.count(b)}
    if hits["v18_kr"]["count"]!=1 or any(v["count"] for k,v in hits.items() if k!="v18_kr"):
        raise ValueError("unexpected candidate policy table matches")
    if image.count(LOG)!=1:
        raise ValueError("unexpected V1.8 log fingerprint")
    return {"status":"STATIC_VERIFIED","scope":"table and log fingerprint only",
            "boot_sha256":sha(data),"payload_sha256":sha(payload),
            "image_sha256":sha(image),"image_bytes":len(image),
            "lz4_trailer_offset":pos,"first_appended_fdt_offset":pos+4,
            "table_matches":hits,"v18_log_offset":image.find(LOG),
            "ikconfig_present":b"IKCFG_ST" in image}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("boot",type=Path)
    a=p.parse_args()
    try:
        print(json.dumps(inspect_boot(a.boot.read_bytes()),indent=2))
        return 0
    except (ValueError,OSError,struct.error) as e:
        print(json.dumps({"status":"BLOCKED","error":str(e)}))
        return 1

if __name__=="__main__":
    raise SystemExit(main())
