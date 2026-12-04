# Anna kernel port (B)
Base: 1a54bae998d152f131c1bc57de8a485bb8ba26a9. Evidence: [S2 binding](STOCK_AUDIO_S2.md), [S2 runtime](STOCK_AUDIO_S2_RUNTIME.md), [stock baseline](STOCK_BASELINE.md). Only X800L20j is in scope here.
## Source selection
Candidate, not shared lock: LineageOS android_kernel_lge_msm8996 lineage-22.2, d06f8fdaba1f951e917c71965605dd3fd4dc8734, Linux 4.4.302 (Makefile), GPL v2 (COPYING). Official V20 Android 15 uses 4.4 per https://github.com/LineageOS/lineage_wiki/blob/main/_data/devices/vs995.yml. Pinned common BoardConfig: msm8996 45e3845fa4a663ee2ad9548fc590876a864ed3df; V20 587a3fe64b091fea2040a9611563c997daf8726f; Apache-2.0 headers. Shared source lock belongs to M/E; this branch does not modify it.
Stock 3.18.71-perf+ cannot be assumed ABI-compatible with 4.4. LG-G6 fork lineage-21 87dc4869fa116512eb430bc1ee25316e13d7c58f is a reference, not baseline; avoid voltage/thermal tuning. LG source portal https://opensource.lge.com/product and exact-model firmware candidate https://lg-firmwares.com/downloads-file/19809/X800L20j_00_0426 are leads only; no archives downloaded, no SHA256 or stock GPL provenance verified. Listing names X800L20j_00_0426.kdz, 2.52 GiB, third-party hash a9f1cd16444bf6851111603daf442c3b (not verified).
## Implementation
Patch adds an opt-in board namespace CONFIG_MACH_MSM8996_ANNA, selects MACH_LGE and routes DT selection to lge/anna/x800l; blocks absent DTS and conflicting LGE selections. It does not enable ELSA/H1/LUCYE, infer board wiring or supply a placeholder DT. The selection fragment is not a defconfig suitable for boot. Actual hardware patch/config must be reviewed against stock source/DTB; no anna build may use V20 DTS renamed. Preserve physical display initialization, crop only when evidence supports it. The V20 disable-second-screen option depends on ELSA and cannot be assumed to work for anna. Audit every machine-gated driver before enabling.
## Audio handoff
V20 common config selects CONFIG_SND_SOC_ES9018; sound/soc/codecs/Makefile maps it to es9218.o. es9218.c matches S mixer names Es9218 Bypass, NORMAL_HARMONIC, ADVANCE_HARMONIC, AUX_HARMONIC; es9218p.c uses several LEFT/RIGHT variants. Both drivers advertise dac,es9218-codec and MODULE_LICENSE("GPL"), so compatible or name alone cannot prove exact chip. D owns mixer/amp/PCM behavior, B owns verified wiring, binding and machine config. S2 verifies es9218-codec bound at 0x48; bus 6 is observation only. The upstream ES9018 machine DAI is already LPASS_BE_SEC_MI2S_RX (msm-dai-q6-mi2s.1 / es9218-hifi); TERT is a separate stub route. Patch 0002 removes the fixed adapter-name binding for anna and requires a dedicated OF phandle, preserving other LGE targets. Use anna-audio.config only with reviewed DTS/DTB; no codec register, gain or sample-rate modifications by B.
## Offline commands
```sh
git clone --branch lineage-22.2 https://github.com/LineageOS/android_kernel_lge_msm8996.git kernel-src
git -C kernel-src checkout --detach d06f8fdaba1f951e917c71965605dd3fd4dc8734
python3 -m unittest discover -s tests -p test_kernel_tools.py
python3 tools/kernel/dtb_diff.py scan /private/boot.img --extract-dir /private/dtbs
python3 tools/kernel/dtb_diff.py diff /private/stock.dtb /private/candidate.dtb > /private/dt-diff.json
python3 tools/kernel/config_diff.py diff /private/stock.config /private/candidate.config
# Explicit, compatible compiler installed by E; examples, not yet locked:
export CC=aarch64-linux-gnu-gcc CROSS_COMPILE=aarch64-linux-gnu-
export CROSS_COMPILE_ARM32=arm-linux-gnueabi-
bash tools/kernel/build_kernel.sh reference kernel-src /tmp/q8-v20-reference
# anna only with reviewed hardware patch/config; substitute actual SHA256s:
bash tools/kernel/build_kernel.sh anna kernel-src /tmp/q8-anna /private/hardware.patch PATCH_SHA256 /private/hardware.config CONFIG_SHA256
```
Install GNU make, git, Python 3.10+, a compatible arm64/arm32 toolchain, bc, bison, flex, OpenSSL/ELF development headers, dtc (for DTS input), and other upstream dependencies as required. E must pin toolchain distribution, host environment and dependencies before calling a release reproducible; script pins source, records config, compiler, patch, DTBs, image hashes. Standalone DTS requires preprocessing of CPP includes first. DTB scan finds validated FDT v17 candidates, not necessarily board-selected DTB; handles raw and appended FDT, not all vendor containers or compression. Raw diffs do not normalize phandles. Keep firmware and raw diffs local.
## Gates
- Reference kernel build is only a V20 compile control, not anna or Android compatibility.
- No boot.img packaging, flashable ZIP, recovery or device operations.
- C must obtain actual boot header/page size/cmdline/offsets and DTB selection from A; common BoardConfig values (4096, Image.gz-dtb, base 0x80000000) are V20 candidates only.
- S/A provide exact X800L source/DTB and configuration, not repeated denied live probes.
- Hardware status: BLOCKED (see report). No hardware values guessed.

## S2 follow-up: historical ANNA source discovery and board selection

- Exact-version candidate [DevG6/kernel_lge_msm8996_2019](https://github.com/DevG6/kernel_lge_msm8996_2019/tree/79d18034b87a8c73e6ae27a3e8a6b1014c9ca6bf/arch/arm64/boot/dts/lge/msm8996-anna_kr) (3.18.71, 2018-09-17 LG base import) is a community mirror, not verified X800L20j release. GPLv2 COPYING checked. It is incomplete for the anna_kr include graph (connectivity include 404).
- [shminer/android_kernel_lge_g5](https://github.com/shminer/android_kernel_lge_g5/tree/88d0b6e4ed4b2540849da90c51eb776449bd2476/arch/arm64/boot/dts/lge/msm8996-anna_kr) (3.18.109) contains matching audio literals and anna_lgu_kr_common / perf defconfig paths. Neither source proves the live PCB revision. Additional source candidates recorded in kernel/anna/historical-board-candidates.json.
- Historical MSM8996 v3 Korean DTS board-id pairs: rev0 0x308/0, revA 0x608/0, revB 0x708/0, rev1.0 0xc08/0. Rev0 sound uses SD0 / line mask 1; revA/B/1.0 use SD1 / line mask 2. Copying V20 revA sound (SD0) risks the wrong physical path. Do not choose a revision from SoC rev3.1.
- Historical ESS GPIO properties and controller node are preserved as reference data in the JSON, not enabled DTS. The physical controller identity and node mappings must be confirmed by selected stock DTB. Panel sources reference SW49407 DSC QHD command/video and LM3697; touch, PMIC, USB and power files exist, but no electrical validation. Do not transplant initialization commands or battery profile without matching stock.
- Upstream es9218.c retains old ANNA_KR/ANNA_GLOBAL_COM condition forcing HW_REV_B. Do NOT activate these legacy symbols to obtain a different register path. Verify board revision parsing and codec revision/ear-dbg behavior with D before first boot. Both ES9218 variants advertise the same compatible; mixer names + S2 are strong evidence for ES9018 selection but do not measure chip revision.
- Upstream ES9218_RATES includes 96/192 kHz but not 44.1 kHz; ES9218_FORMATS lists S24_LE, not S24_3LE, while machine sec_mi2s_bit_format can accept S24_3LE. No rate/format expansion is authorized by S2: framework/HAL packed PCM24 does not establish kernel format or DAC clock. D owns conversion/rate/gain changes; 44.1 native is a later improvement.
- Port DTS binding: label the reviewed enabled sound-9335 node anna_sound and codec node anna_es9218; include kernel/anna/dts/anna-es9218-link.dtsi after the nodes. That include only adds the phandle, and must be copied by the reviewed hardware patch into the actual kernel source. No fixed Linux I2C number. Keep existing asoc-cpu/asoc-platform/asoc-codec lists intact.
- For an audio-enabled anna build set ANNA_STOCK_DTB to the explicitly selected individual X800L20j DTB and ANNA_STOCK_DTB_SHA256 to its verified SHA256. The build compiles DTBs first; each must structurally match stock board-id, controller, line masks, pinctrl and GPIO provider/specifier before Image.gz-dtb. The gate intentionally blocks path changes pending reviewed mapping; phandle numbering is resolved. It is not proof of hardware correctness.
- Offline verification: python3 tools/kernel/dtb_audio_gate.py candidate.dtb --stock selected-stock.dtb ; python3 -m unittest discover -s tests -p test_anna_audio_dtb.py -v. No stock comparison is accepted for an audio-enabled build.
- CI B kernel offline checks tests fixtures, bash syntax, and patch applicability against three actual pinned source files; reference-compile is an experimental V20 build attempt using Ubuntu package toolchain, not reproducible release approval. No proprietary inputs or binary outputs uploaded.
