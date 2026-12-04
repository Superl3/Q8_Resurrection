# Anna kernel port (B)
Base: 1a54bae998d152f131c1bc57de8a485bb8ba26a9. Evidence: [S2 binding](STOCK_AUDIO_S2.md), [S2 runtime](STOCK_AUDIO_S2_RUNTIME.md), [stock baseline](STOCK_BASELINE.md). Only X800L20j is in scope here.
## Source selection
Candidate, not shared lock: LineageOS android_kernel_lge_msm8996 lineage-22.2, d06f8fdaba1f951e917c71965605dd3fd4dc8734, Linux 4.4.302 (Makefile), GPL v2 (COPYING). Official V20 Android 15 uses 4.4 per https://github.com/LineageOS/lineage_wiki/blob/main/_data/devices/vs995.yml. Pinned common BoardConfig: msm8996 45e3845fa4a663ee2ad9548fc590876a864ed3df; V20 587a3fe64b091fea2040a9611563c997daf8726f; Apache-2.0 headers. Shared source lock belongs to M/E; this branch does not modify it.
Stock 3.18.71-perf+ cannot be assumed ABI-compatible with 4.4. LG-G6 fork lineage-21 87dc4869fa116512eb430bc1ee25316e13d7c58f is a reference, not baseline; avoid voltage/thermal tuning. LG source portal https://opensource.lge.com/product and exact-model firmware candidate https://lg-firmwares.com/downloads-file/19809/X800L20j_00_0426 are leads only; no archives downloaded, no SHA256 or stock GPL provenance verified. Listing names X800L20j_00_0426.kdz, 2.52 GiB, third-party hash a9f1cd16444bf6851111603daf442c3b (not verified).
## Implementation
Patch adds an opt-in board namespace CONFIG_MACH_MSM8996_ANNA, selects MACH_LGE and routes DT selection to lge/anna/x800l; blocks absent DTS and conflicting LGE selections. It does not enable ELSA/H1/LUCYE, infer board wiring or supply a placeholder DT. The selection fragment is not a defconfig suitable for boot. Actual hardware patch/config must be reviewed against stock source/DTB; no anna build may use V20 DTS renamed. Preserve physical display initialization, crop only when evidence supports it. The V20 disable-second-screen option depends on ELSA and cannot be assumed to work for anna. Audit every machine-gated driver before enabling.
## Audio handoff
V20 common config selects CONFIG_SND_SOC_ES9018; sound/soc/codecs/Makefile maps it to es9218.o. es9218.c matches S mixer names Es9218 Bypass, NORMAL_HARMONIC, ADVANCE_HARMONIC, AUX_HARMONIC; es9218p.c uses several LEFT/RIGHT variants. Both drivers advertise dac,es9218-codec and MODULE_LICENSE("GPL"), so compatible or name alone cannot prove exact chip. D owns mixer/amp/PCM behavior, B owns verified wiring, binding and machine config. S2 verifies es9218-codec bound at 0x48; bus 6 is observation only. The upstream ES9018 machine DAI is already LPASS_BE_SEC_MI2S_RX (msm-dai-q6-mi2s.1 / es9218-hifi); TERT is a separate stub route. Patch 0002 removes the fixed adapter-name binding for anna and requires a dedicated OF phandle, preserving other LGE targets. Use anna-audio.config for offline DAP compilation; actual wiring/DTB review remains mandatory for installation. W2 separately owns codec/board corrections.
## Offline commands (W1)

See [BUILD.md](BUILD.md) for the single pinned Clang/GCC development recipe. Use:

    bash tools/kernel/build_kernel.sh reference "$KERNEL" "$OUT/reference" "$CLANG" "$GCC64" "$GCC32" dtbs
    bash tools/kernel/build_kernel.sh diagnostic "$KERNEL" "$OUT/diagnostic" "$CLANG" "$GCC64" "$GCC32" objects
    bash tools/kernel/build_kernel.sh dap "$KERNEL" "$OUT/dap" "$CLANG" "$GCC64" "$GCC32" vmlinux

The ordered kernel/anna/series controls the development patch set. Stock DT comparison is independent from compilation and mandatory before any install consideration. W2 corrections are integrated separately; the W1+W2 verified composition and exact identities are in reports/integration/W1-BUILD.md.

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
- Stock comparison is a separate hardware check, not a prerequisite to offline compilation. Compare the selected stock DTB to its exact candidate, or use W2's tuple-paired DTB set comparison after integration. Do not infer electrical equivalence from a compiler or structure-only PASS.
- Offline verification: python3 tools/kernel/dtb_audio_gate.py candidate.dtb --stock selected-stock.dtb ; python3 -m unittest discover -s tests -p test_anna_audio_dtb.py -v.
- Public CI checks fixtures, shell syntax and source patch context. The actual pinned compiler is exercised on trusted local Linux; no proprietary inputs or binary outputs uploaded.
