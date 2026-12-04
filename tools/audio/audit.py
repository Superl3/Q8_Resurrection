#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Compare local extracted stock and proposed XMLs, generate reviewed route header.
No firmware distribution, device commands or register/volume writes.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

FILES = ("mixer_paths_tasha.xml", "audio_platform_info.xml",
         "audio_policy_configuration.xml")
AUX_FILES = ("audio_effects.xml", "audio_output_policy.conf",
             "audio_tuning_mixer.txt", "listen_platform_info.xml")
SAFE = re.compile(r"[A-Za-z0-9_ .+-]{1,100}\Z")
ESS = re.compile(r"es90|es92|hifi|quad.?dac|tert.mi2s|sec.mi2s|dop", re.I)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_xml(path):
    data = path.read_bytes()
    if b"<!DOCTYPE" in data.upper() or b"<!ENTITY" in data.upper():
        raise ValueError("DTD/entity declarations not permitted")
    return ET.fromstring(data)


def inventory(directory, policy_path=None):
    mixer, platform = (read_xml(directory / f) for f in FILES[:2])
    policy = read_xml(policy_path or directory / FILES[2])
    if mixer.tag != "mixer" or platform.tag != "audio_platform_info" or policy.tag != "audioPolicyConfiguration":
        raise ValueError("unexpected XML root")
    paths = {}
    for p in mixer.findall("./path"):
        name = p.attrib["name"]
        if name in paths:
            raise ValueError("duplicate path: " + name)
        paths[name] = [(c.tag, c.get("name", ""), c.get("id", ""), c.get("value", ""))
                       for c in p]
    def expand(name, stack=()):
        if name in stack or name not in paths:
            raise ValueError("cyclic/missing mixer path: " + name)
        result = []
        for tag, key, idx, value in paths[name]:
            if tag == "path":
                result += expand(key, stack + (name,))
            elif tag == "ctl":
                result.append((key, idx, value))
            else:
                raise ValueError("unsupported mixer element " + tag)
        return tuple(result)
    backends = {}
    for d in platform.iter("device"):
        if "backend" in d.attrib:
            name = d.attrib["name"]
            value = (d.get("backend"), d.get("interface"))
            if name in backends and backends[name] != value:
                raise ValueError("conflicting backend " + name)
            backends[name] = value
    direct = []
    for module in policy.findall(".//module"):
        if module.get("name") != "primary":
            continue
        ports = {p.get("tagName") for p in module.findall("./devicePorts/devicePort")
                 if p.get("type") == "AUDIO_DEVICE_OUT_WIRED_HEADPHONE"}
        routed = set()
        for route in module.findall("./routes/route"):
            if route.get("sink") in ports:
                routed.update(x.strip() for x in route.get("sources", "").split(","))
        for p in module.findall("./mixPorts/mixPort"):
            if ("AUDIO_OUTPUT_FLAG_DIRECT" not in p.get("flags", "").split("|")
                    or p.get("role") != "source"):
                continue
            for profile in p.findall("profile"):
                direct.append(dict(name=p.get("name"), wired=p.get("name") in routed,
                    format=profile.get("format", ""), rates=profile.get("samplingRates", ""),
                    channels=profile.get("channelMasks", "")))
    return dict(paths={k: expand(k) for k in paths},
                controls={c.get("name") for c in mixer.iter("ctl") if c.get("name")},
                defaults=tuple((c.get("name"), c.get("id"), c.get("value"))
                               for c in mixer.findall("./ctl")),
                backends=backends, direct=direct,
                pcm=sorted((x.get("name", ""), x.get("type", ""), x.get("id", ""))
                           for x in platform.iter("usecase") if "id" in x.attrib))


def compare(stock, port):
    a, b = inventory(stock), inventory(port)
    x, y = set(a["paths"]), set(b["paths"])
    # Report differences by name only, never emit proprietary mixer values.
    return dict(status="STATIC_VERIFIED", stock_only_paths=sorted(x-y),
                port_only_paths=sorted(y-x),
                changed_paths=sorted(k for k in x&y if a["paths"][k] != b["paths"][k]),
                stock_only_controls=sorted(a["controls"]-b["controls"]),
                port_only_controls=sorted(b["controls"]-a["controls"]),
                default_sequence_equal=a["defaults"]==b["defaults"],
                ess_backend_changes=sorted(k for k in set(a["backends"])|set(b["backends"])
                    if ESS.search(k + str(a["backends"].get(k)) + str(b["backends"].get(k)))
                    and a["backends"].get(k)!=b["backends"].get(k)),
                pcm_mapping_equal=a["pcm"]==b["pcm"],
                stock_direct=a["direct"], port_direct=b["direct"])


def has_direct_rates(info):
    found = set()
    for p in info["direct"]:
        if p["wired"] and p["format"] == "AUDIO_FORMAT_PCM_24_BIT_PACKED" and (
                "AUDIO_CHANNEL_OUT_STEREO" in re.split("[,| ]+", p["channels"])):
            found.update(re.split("[,| ]+", p["rates"]))
    return {"96000", "192000"} <= found


def make_header(directory, review, policy_path=None):
    if (review.get("model"), review.get("firmware")) != ("LGM-X800L", "X800L20j"):
        raise ValueError("only X800L20j reviewed evidence supported")
    for flag in ("reviewed", "kernel_mute_gain_reviewed", "backend_routes_reviewed", "concurrent_routes_reviewed"):
        if review.get(flag) is not True:
            raise ValueError("missing explicit review: " + flag)
    if not isinstance(review.get("evidence"), str) or not review["evidence"].strip():
        raise ValueError("evidence reference required")
    for f in FILES + AUX_FILES:
        path = (policy_path or directory / f) if f == FILES[2] else directory / f
        if not path.is_file() or path.stat().st_size == 0:
            raise ValueError("missing/empty local config " + f)
        if sha(path) != review.get("sha256", {}).get(f):
            raise ValueError("review hash mismatch " + f)
    i = inventory(directory, policy_path)
    keys = ("bypass_backend", "bypass_interface", "bypass_path",
            "hifi_backend", "hifi_interface", "hifi_path")
    vals = [review.get(k) for k in keys]
    if not all(isinstance(v, str) and SAFE.fullmatch(v) and v.strip() for v in vals):
        raise ValueError("invalid route identifier")
    if review["hifi_interface"] != "SEC_MI2S_RX" or (
            review["hifi_backend"].split() != ["headphones", "tert-mi2s-headphones"]):
        raise ValueError("ESS backend/interface differs from stock evidence")
    if review["hifi_path"] == review["bypass_path"]:
        raise ValueError("require distinct complete reviewed paths")
    if (review["bypass_backend"], review["bypass_interface"]) != i["backends"].get("SND_DEVICE_OUT_HEADPHONES"):
        raise ValueError("bypass platform mapping not established")
    for k in ("bypass_path", "hifi_path"):
        path = review[k]
        if path not in i["paths"] or not i["paths"][path]:
            raise ValueError("missing/empty path " + path)
        if "Es9218 Bypass" not in {x[0] for x in i["paths"][path]}:
            raise ValueError("explicit bypass control required for " + path)
    if not has_direct_rates(i):
        raise ValueError("96/192k packed PCM24 stereo wired DIRECT profiles missing")
    names = ("DEFAULT_BACKEND", "DEFAULT_INTERFACE", "ESS_BYPASS_MODE_MIXER_PATH",
             "HIFI_DAC_BACKEND", "HIFI_DAC_INTERFACE", "ESS_HIFI_MODE_MIXER_PATH")
    return ("#pragma once\n/* Local reviewed route contract; NOT hardware verification. */\n"
            "#define ANNA_DAC_CONFIG_REVIEWED 1\n" +
            "".join('#define %s "%s"\n' % pair for pair in zip(names, vals)))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="mode", required=True)
    c = sub.add_parser("compare")
    c.add_argument("stock", type=Path)
    c.add_argument("port", type=Path)
    h = sub.add_parser("header")
    h.add_argument("directory", type=Path)
    h.add_argument("--policy", type=Path, help="exact C-owned policy XML installed in ROM")
    a = p.parse_args()
    if a.mode == "compare":
        print(json.dumps(compare(a.stock, a.port), indent=2))
    else:
        data = make_header(a.directory, json.loads((a.directory / "review.json").read_text()), a.policy)
        with (a.directory / "dac_plugin.h").open("x") as f:
            f.write(data)
        print("Generated reviewed header; no device validation.")


if __name__ == "__main__":
    main()
