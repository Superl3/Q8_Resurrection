# Anna kernel port (B)
Base: ec09080bb763c7b035afa41dc6fe319df8cca653. Evidence: [S snapshot](https://github.com/Superl3/Q8_Resurrection/tree/585965cb8f5688ef709c449137b2fd3da99b92e7/docs). Only X800L20j is in scope here.
## Source selection
Candidate, not shared lock: LineageOS android_kernel_lge_msm8996 lineage-22.2, d06f8fdaba1f951e917c71965605dd3fd4dc8734, Linux 4.4.302 (Makefile), GPL v2 (COPYING). Official V20 Android 15 uses 4.4 per https://github.com/LineageOS/lineage_wiki/blob/main/_data/devices/vs995.yml. Pinned common BoardConfig: msm8996 45e3845fa4a663ee2ad9548fc590876a864ed3df; V20 587a3fe64b091fea2040a9611563c997daf8726f; Apache-2.0 headers. Shared source lock belongs to M/E; this branch does not modify it.
Stock 3.18.71-perf+ cannot be assumed ABI-compatible with 4.4. LG-G6 fork lineage-21 87dc4869fa116512eb430bc1ee25316e13d7c58f is a reference, not baseline; avoid voltage/thermal tuning. LG source portal https://opensource.lge.com/product and exact-model firmware candidate https://lg-firmwares.com/downloads-file/19809/X800L20j_00_0426 are leads only; no archives downloaded, no SHA256 or stock GPL provenance verified. Listing names X800L20j_00_0426.kdz, 2.52 GiB, third-party hash a9f1cd16444bf6851111603daf442c3b (not verified).
## Implementation
Patch adds an opt-in board namespace CONFIG_MACH_MSM8996_ANNA, selects MACH_LGE and routes DT selection to lge/anna/x800l; blocks absent DTS and conflicting LGE selections. It does not enable ELSA/H1/LUCYE, infer board wiring or supply a placeholder DT. The selection fragment is not a defconfig suitable for boot. Actual hardware patch/config must be reviewed against stock source/DTB; no anna build may use V20 DTS renamed. Preserve physical display initialization, crop only when evidence supports it. The V20 disable-second-screen option depends on ELSA and cannot be assumed to work for anna. Audit every machine-gated driver before enabling.
## Audio handoff
V20 common config selects CONFIG_SND_SOC_ES9018; sound/soc/codecs/Makefile maps it to es9218.o. es9218.c matches S mixer names Es9218 Bypass, NORMAL_HARMONIC, ADVANCE_HARMONIC, AUX_HARMONIC; es9218p.c uses several LEFT/RIGHT variants. Both drivers advertise dac,es9218-codec and MODULE_LICENSE("GPL"), so compatible or name alone cannot prove exact chip. D owns mixer/amp/PCM behavior, B owns verified wiring, binding and machine config. Stock SEC_MI2S_RX vs candidate SND_USE_TERT_MI2S requires route audit; do not silently remap. Need exact stock driver, I2C binding, clock, GPIO, regulator and safe power/impedance sequence before enabling.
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
