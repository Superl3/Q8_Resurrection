#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Validate the staged anna DIRECT policy against S2, not physical hardware."""
from pathlib import Path
import argparse
import xml.etree.ElementTree as ET

RATES = {"96000", "192000"}
FORMAT = "AUDIO_FORMAT_PCM_24_BIT_PACKED"
MASK = "AUDIO_CHANNEL_OUT_STEREO"
WIRED = "AUDIO_DEVICE_OUT_WIRED_HEADPHONE"


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def one(items, name):
    require(len(items) == 1, f"expected exactly one {name}")
    return items[0]


def tokens(value):
    return {v.strip() for v in value.split(",") if v.strip()}


def direct_profile(profile):
    return (profile.get("format") == FORMAT and
            tokens(profile.get("samplingRates", "")) == RATES and
            tokens(profile.get("channelMasks", "")) == {MASK})


def validate(root):
    require(root.tag == "audioPolicyConfiguration", "not an audio policy")
    module = one(root.findall("./modules/module[@name='primary']"), "primary module")
    ports = module.findall("./mixPorts/mixPort")
    direct = one([p for p in ports if p.get("name") == "direct_pcm"], "direct_pcm")
    require(direct.get("role") == "source" and direct.get("flags") == "AUDIO_OUTPUT_FLAG_DIRECT",
            "direct_pcm must be non-offload DIRECT source")
    require(direct_profile(one(direct.findall("profile"), "DIRECT profile")),
            "DIRECT must be exactly packed PCM24 stereo 96/192 kHz")
    for name in ("primary output", "deep_buffer"):
        port = one([p for p in ports if p.get("name") == name], name)
        require(any(p.get("format") == "AUDIO_FORMAT_PCM_16_BIT" and
                    tokens(p.get("samplingRates", "")) == {"48000"} and
                    tokens(p.get("channelMasks", "")) == {MASK}
                    for p in port.findall("profile")), "missing stock-like mixer: " + name)
    wired = one(module.findall(f"./devicePorts/devicePort[@type='{WIRED}']"), "wired headphone")
    require(wired.get("role") == "sink" and wired.get("tagName"), "bad wired sink")
    require(any(direct_profile(p) for p in wired.findall("profile")), "missing wired hi-res profile")
    routes = module.findall("./routes/route")
    routed = [r for r in routes if "direct_pcm" in tokens(r.get("sources", ""))]
    route = one(routed, "DIRECT route")
    require(route.get("sink") == wired.get("tagName") and route.get("type") == "mix",
            "DIRECT route must be wired headphone only")
    require({"primary output", "deep_buffer"} <= tokens(route.get("sources", "")),
            "wired mixer fallback removed")
    attached = [n.text for n in module.findall("./attachedDevices/item")]
    require(wired.get("tagName") not in attached, "wired headphone cannot be permanently attached")
    require(module.findtext("defaultOutputDevice") != wired.get("tagName"), "wired headphone cannot be default")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("policy", type=Path)
    args = parser.parse_args()
    try:
        validate(ET.parse(args.policy).getroot())
    except (OSError, ET.ParseError, ValueError) as exc:
        parser.exit(1, f"BLOCKED: {exc}\n")
    print("PASS: S2 candidate DIRECT policy structure (not HAL or hardware validation)")


if __name__ == "__main__":
    main()
