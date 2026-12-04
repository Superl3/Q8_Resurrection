#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Verify actual W4 source-only config and optionally exact W1 make wiring.
This is GNU Make/C-header verification, not Android Soong compilation.
"""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT=Path(__file__).resolve().parents[2]
MODULES={"audio.primary.msm8996","audio_amplifier.lge",
         "vendor.lge.hardware.audio.dac.control@2.0-service",
         "android.hardware.audio.service.lge_msm8996"}

def run_make(cwd,text):
    return subprocess.run(["make","--no-print-directory","-f","-","probe"],
        cwd=cwd,input=text,text=True,capture_output=True)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--caf",type=Path,required=True)
    p.add_argument("--lge",type=Path,required=True)
    p.add_argument("--w1-ref",help="exact local W1 Git commit to verify")
    args=p.parse_args()
    r=run_make(ROOT,"""include device/lge/anna/config/audio-development.mk
.PHONY: probe
probe:
\t@test "$(ANNA_AUDIO_SOURCE_ONLY)" = true
\t@echo W4 source-only flag enabled
""")
    assert r.returncode==0,r.stderr
    print(r.stdout.strip())
    r=run_make(ROOT,"""include device/lge/anna/audio/board.mk
.PHONY: probe
probe:
\t@echo release
""")
    assert r.returncode!=0 and "reviewed D bring-up flag required" in r.stderr,r.stderr
    print("Original release gate still rejects missing approval")
    for repo,rel in ((args.caf,"hal/Android.mk"),(args.lge,"amplifier/Android.mk")):
        src=(repo/rel).read_text()
        assert "ifeq ($(ANNA_AUDIO_SOURCE_ONLY),true)\nLOCAL_CFLAGS += -DANNA_AUDIO_SOURCE_ONLY\nendif" in src
    with tempfile.TemporaryDirectory() as tmp:
        t=Path(tmp)
        (t/"anna_dac_config.h").write_bytes((args.caf/"hal/anna_dac_config.h").read_bytes())
        (t/"anna_dac_config_override.h").write_text("#error override_must_not_be_used\n")
        code='#include "anna_dac_config.h"\n_Static_assert(ANNA_DAC_CONFIG_REVIEWED == 0, "dev guard");\n'
        subprocess.run(["cc","-DANNA_AUDIO_SOURCE_ONLY","-I",str(t),"-fsyntax-only","-x","c","-"],
                       input=code,text=True,check=True)
        print("Source-only header ignores present override: PASS")
        if args.w1_ref:
            # Use the real exact W1 files, with the actual tracked W4 config.
            for rel in ("device/lge/anna/BoardConfig.mk",
                        "device/lge/anna/audio/source-board.mk",
                        "device/lge/anna/audio/source-product.mk"):
                dst=t/rel
                dst.parent.mkdir(parents=True,exist_ok=True)
                dst.write_bytes(subprocess.check_output(
                    ["git","-C",str(ROOT),"show",args.w1_ref+":"+rel]))
            rel="device/lge/anna/config/audio-development.mk"
            (t/rel).parent.mkdir(parents=True,exist_ok=True)
            (t/rel).write_bytes((ROOT/rel).read_bytes())
            r=run_make(t,"""TARGET_PRODUCT := lineage_anna_dev
TARGET_COPY_OUT_VENDOR := vendor
include device/lge/anna/BoardConfig.mk
include device/lge/anna/audio/source-product.mk
.PHONY: probe
probe:
\t@echo FLAGS=$(AUDIO_FEATURE_ENABLED_EXT_AMPLIFIER),$(BOARD_LGE_HAS_HIFI_QUAD_DAC),$(ANNA_AUDIO_SOURCE_ONLY)
\t@echo PACKAGES=$(PRODUCT_PACKAGES)
\t@echo COPIES=$(PRODUCT_COPY_FILES)
""")
            assert r.returncode==0,r.stderr
            rows=dict(x.split("=",1) for x in r.stdout.splitlines())
            assert rows["FLAGS"]=="true,true,true",rows
            assert MODULES <= set(rows["PACKAGES"].split()),rows
            assert rows["COPIES"]=="",rows
            print("W1 exact "+args.w1_ref+" source-only BoardConfig/product wiring: PASS (4 audio targets, no private copy)")
if __name__=="__main__":
    main()
