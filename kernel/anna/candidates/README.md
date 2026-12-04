# ANNA historical X800L DTS source candidate

GPL-2.0 source candidate from the exact public historical ANNA source commit in source-blobs.json, adapted to pinned LineageOS 4.4.302. Retains source copyright notices. Not the exact OEM X800L20a source or a reviewed hardware patch. Applied only by the explicit W2 offline ANNA development profile.

Eight historical board candidates compile with the pinned kernel DTC; all match a 20a SoC/board tuple. W2 corrects inherited sleep pin bias and compares each full SoC/board/PMIC tuple to its own stock DTB. The final eight pairs remain blocked on GPIO provider/controller differences; panel and power differences remain. No gate override, live board selection, boot or flash authorization.

Changes: include 4.4 MTP common, reuse 4.4 common-camera cleanup, normalize the TLMM and PCIe unit address spelling, move battery data to the 4.4 vendor node without modifying numerical settings, attach the existing anna ES9218 phandle contract, and relocate source into anna/x800l with adjusted relative include paths. Historical panel, charger, and battery values are not approved merely because compilation succeeds. Review against 20a and 20j evidence, including every charger/CPR/panel change, before applying this as the reviewed hardware patch. No proprietary stock payloads in this patch.


## Historical F reproduction (superseded for W2)

Use the pinned kernel, Clang and both GCC checkouts in SOURCE_LOCK and the host prerequisites in BUILD.md. In a new detached worktree of the pinned kernel, apply the two staging patches and the candidate patch (never apply to another board's source).

    git -C <kernel> worktree add --detach <scratch-kernel> d06f8fdaba1f951e917c71965605dd3fd4dc8734
    git -C <scratch-kernel> apply <project>/kernel/anna/patches/0001-anna-board-selection.patch
    git -C <scratch-kernel> apply <project>/kernel/anna/patches/0002-anna-es9218-of-binding.patch
    git -C <scratch-kernel> apply <project>/kernel/anna/candidates/0003-x800l-historical-dts-candidate.patch

Set PATH to the real clang and GCC bin directories and host dependencies; no flattened GCC wrappers. Run the following in Bash, replacing paths with the actual absolute locations:

    m=(make -C <scratch-kernel> O=<new-out> ARCH=arm64 CC=<clang>/bin/clang CROSS_COMPILE=<gcc64>/bin/aarch64-linux-android- CROSS_COMPILE_ARM32=<gcc32>/bin/arm-linux-androideabi- CLANG_TRIPLE=aarch64-linux-gnu-)
    "${m[@]}" vendor/lge/lge_msm8996_defconfig
    cd <scratch-kernel>
    bash scripts/kconfig/merge_config.sh -m -O <new-out> <new-out>/.config <project>/kernel/anna/anna-selection.config <project>/kernel/anna/anna-audio.config <project>/kernel/anna/candidates/hardware-candidate.config
    "${m[@]}" olddefconfig
    python3 <project>/tools/kernel/config_diff.py require <new-out>/.config <project>/kernel/anna/anna-selection.config <project>/kernel/anna/anna-audio.config <project>/kernel/anna/candidates/hardware-candidate.config --anna
    "${m[@]}" -j12 dtbs
    "${m[@]}" -j12 vmlinux

This builds a non-installable ELF and candidate DTBs only. Do not run Image.gz-dtb/boot/recovery packaging or use these DTBs on the device. The first vmlinux attempt used only selection/audio fragments, failed at SKIP_ROI_SIZE because upstream AOD assumes another board's ROI. The candidate hardware fragment adds stock-evidenced available driver switches and disables optional AOD (no invented ROI constant). It is not a reviewed final defconfig. Exact results and hashes in F-FINAL.

### F v2 result
Hardware candidate fragment resolves Kconfig and builds all eight DTBs with identical SHA-256 values. Final vmlinux link fails on board-specific panel power/reset/shutdown/on/off symbols. Do not treat these DTBs as installable or enable foreign display board macros. See reports/integration/F-FINAL.md for evidence and review requirements.

## W2/W3 offline development profile

See [W2/W3 report](../../../reports/kernel/W2-W3-KERNEL.md) for exact source,
artifact hashes, validation and remaining blockers. Use the pinned toolchain
checkouts from SOURCE_LOCK; PATH must contain Clang and both real GCC toolchains.
Set CC, CROSS_COMPILE, CROSS_COMPILE_ARM32 and CLANG_TRIPLE explicitly:

    CC=<clang>/bin/clang CROSS_COMPILE=<gcc64>/bin/aarch64-linux-android- CROSS_COMPILE_ARM32=<gcc32>/bin/arm-linux-androideabi- CLANG_TRIPLE=aarch64-linux-gnu- bash tools/kernel/build_kernel.sh anna <clean-pinned-kernel> <new-out>

Optional ANNA_STOCK_DIR points at the eight individually extracted, hash-pinned
X800L20a DTBs; stock comparison does not control compilation. Power bindings are
audited independently with:

    python3 tools/kernel/dtb_power_gate.py <new-out>/kbuild/arch/arm64/boot/dts <new-out>/resolved.config

W2 BUILD_VERIFIED, W3 BLOCKED. No appended DTB, boot or recovery image.


### W3 guarded continuation

Current `anna` build adds 0007 (stock-evidenced Korean V1.8 pure decision core, host differential tested) and 0008 (ANNA main SMBCHG probe refusal until the actuator and full power policy are integrated). The latter deliberately makes this a non-installable development build, not a safe-to-boot or charging-disabled guarantee. See W2-W3-KERNEL.md for exact new hashes; previous W2 artifacts are preserved separately.

Use `tools/kernel/stock_otp_evidence.py <exact-X800L20a-boot.img>` (liblz4) and `python3 -m unittest discover -s tests` (host C compiler) to reproduce policy evidence and oracle validation. Use `tools/kernel/dtb_spmi_review.py <candidate-dtb-dir> <stock-dtb-dir> --stock-manifest kernel/anna/candidates/stock-comparison.json` to reproduce 8/8 static GPIO address identity, with hardware still BLOCKED. Its nonzero exit is intentional while blocked. Do not treat this review as a substitute for the raw audio or power gate.

### W3 active main-only continuation

The current offline ANNA profile applies 0001 through 0010. 0009 links the
V1.8 OTP state machine to a real checked FG/SMBCHG actuator, holds SMB1351
parallel charging, and gates low-voltage-only main charging on valid
samples and negotiated input. 0010 removes inherited reference-board
display/power properties and restores stock-observed profile fields.
0008 is the fallback guard only for ANNA builds without the new config.
The final full build and 91 host tests pass. This is not an installable
or stock-equivalent charging profile: parallel/HV and deep-suspend charging
are deliberately held, full thermal and runtime hardware review BLOCKED.
See the current [W2/W3 report](../../../reports/kernel/W2-W3-KERNEL.md).
The scoped `dtb_power_display_review.py` resolves phandles, compares
regulator references, power peripheral register/IRQ identifiers and
panel/touch/battery fields per pinned stock tuple. It preserves unresolved
hardware status and exits nonzero. No boot image/flash.
