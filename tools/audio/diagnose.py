#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Offline ALSA capture classifier. Never infer ESS or bit-perfect from PCM alone."""
import argparse
import json
import re
from pathlib import Path


def parse_pcm(text):
    t = text.strip()
    if t == "closed":
        return {"state": "CLOSED"}
    if not t or re.search(r"denied|no such file|not permitted", t, re.I):
        return {"state": "UNAVAILABLE"}
    fields = {}
    for key in ("rate", "channels", "format"):
        m = re.search(r"^" + key + r":\s*(\S+)", t, re.M)
        if m:
            fields[key] = m.group(1)
    if not fields.get("rate", "").isdigit() or not fields.get("channels", "").isdigit() or not fields.get("format"):
        return {"state": "UNPARSED"}
    fields["rate"] = int(fields["rate"])
    fields["channels"] = int(fields["channels"])
    return {"state": "OPEN_PCM_PARAMS", **fields}


def summarize(rate, request, jack, captures):
    rows = [{"id": name, **parse_pcm(data)} for name, data in captures]
    active = [r for r in rows if r["state"] == "OPEN_PCM_PARAMS"]
    return dict(source_rate=rate, dac_preference=request, jack=jack,
                open_pcm=active, matching_pcm=[r["id"] for r in active if r["rate"] == rate],
                nonmatching_pcm=[r["id"] for r in active if r["rate"] != rate],
                counts={s: sum(r["state"]==s for r in rows)
                        for s in ("CLOSED", "UNAVAILABLE", "UNPARSED", "OPEN_PCM_PARAMS")},
                physical_ess_route="NOT_ESTABLISHED", physical_dac_clock="NOT_ESTABLISHED",
                bit_perfect="NOT_ESTABLISHED")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source-rate", type=int, choices=[44100,48000,96000,192000], required=True)
    p.add_argument("--dac-request", choices=["on","off","unknown"], required=True)
    p.add_argument("--jack", choices=["inserted","removed","unknown"], required=True)
    p.add_argument("captures", nargs="+", type=Path)
    a = p.parse_args()
    print(json.dumps(summarize(a.source_rate,a.dac_request,a.jack,
          [(str(i),x.read_text(errors="replace")) for i,x in enumerate(a.captures)]),indent=2))


if __name__ == "__main__":
    main()
