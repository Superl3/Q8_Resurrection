#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Replay ordinary pinned W4 commits in dedicated clean source checkouts.
No private configuration, approval profile or hardware access is needed.
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

ROOT=Path(__file__).resolve().parents[2]
LOCK=ROOT/"reports/audio/w4-source-lock.json"
def git(tree,*args):
    return subprocess.check_output(["git","-C",str(tree),*args],text=True).strip()
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--caf",type=Path,required=True)
    parser.add_argument("--lge",type=Path,required=True)
    args=parser.parse_args()
    lock=json.loads(LOCK.read_text())
    trees={k:getattr(args,k).resolve() for k in ("caf","lge")}
    if trees["caf"]==trees["lge"]:
        parser.error("distinct dedicated checkouts required")
    ident=lock["source_identity"]
    plans=[]
    for key,tree in trees.items():
        s=lock["sources"][key]
        head=git(tree,"rev-parse","HEAD")
        if git(tree,"status","--porcelain") or head not in (s["upstream"],s["downstream"]):
            parser.error(f"{key}: require exact clean upstream or downstream")
        patches=[]
        for patch in s["patches"]:
            f=ROOT/patch["path"]
            if hashlib.sha256(f.read_bytes()).hexdigest()!=patch["sha256"]:
                parser.error(f"patch hash mismatch: {f}")
            patches.append(str(f))
        plans.append((key,tree,s,head,patches))
    for key,tree,s,head,patches in plans:
        if head==s["upstream"]:
            subprocess.run(["git","-C",str(tree),"-c","commit.gpgsign=false",
                "-c","user.name="+ident["name"],"-c","user.email="+ident["email"],
                "am","--committer-date-is-author-date",*patches],check=True)
        if git(tree,"rev-parse","HEAD")!=s["downstream"] or git(tree,"rev-parse","HEAD^{tree}")!=s["downstream_tree"]:
            parser.error(f"{key}: downstream identity mismatch")
        if git(tree,"status","--porcelain"):
            parser.error(f"{key}: dirty downstream checkout")
        print(key,s["downstream"],s["downstream_tree"])
if __name__=="__main__":
    main()
