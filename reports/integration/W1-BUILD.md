# W1 — Reproducible Development Build

Date: 2026-12-05 KST. Development base `d230a48c569d28e6715d0af0188471b55a0ba300` (integration/bringup, PR #9). R1 PR #11 audit `def568d28ae9a4bd1f7451cab98d070db901d33f`, read directly: R1-I01/I02/I03 and R1-V02. Branch rework/w1-build. Code/static verification revision `e34d76baf1852320942f825f5e9cd7793451c156`. **PARTIAL — actual kernel compile and component source sync/replay verified; full Android build remains BLOCKED.**

## R1 dispositions

| Finding | Result |
|---|---|
| I01 | STATIC_VERIFIED: independent development source sync and compile ran without release profile. Real GNU Make parsed the tracked development BoardConfig; release BoardConfig rejected missing reviewed contracts. Release build also denied absent approved manifest/profile. Full Android lunch/m not exercised. |
| I02 | BUILD_VERIFIED: one pinned Kbuild entrypoint, reference DTBs, ANNA diagnostic and DAP objects, and W1+W2 full ANNA vmlinux. Actual Android kernel toolchain/config equivalence and Android HAL compile remain unverified. |
| I03 | STATIC_VERIFIED: physical disk type/capacity and WSL resources measured; full sync guard measured 281297661952 bytes (~262 GiB) on actual C: backing and rejected full sync before download. |
| V02 | PARTIAL: genuine repo init, five real project syncs, device subtree as ordinary local Git project, W4 two downstream commits replayed in actual Android paths. Full transitive resolved manifest, integrated Android product/vendor ABI, Android compiler/linker remain BLOCKED. |

## Implementation

- Normal LineageOS root + repo local manifest. Exact root `05181905a9103bc867995b7fe95cac624ce7ec11`, repo implementation v2.74.1 `83eb32ef8758d5f89bdc7237b7513e40cadd1409`. User-space launcher SHA256 `05f571deafd6ed6da0d20fa707dde29aa5624dbf35553d697a40dbdd4c8d178a`. Real init/re-init tested; no fabricated full manifest. Full sync exports portable pristine base lock only after sync, then replay local downstream sources. Partial sync is explicitly not a full lock. Locked replay of a complete Android checkout remains NOT_EXERCISED.
- Actual compile-only product `lineage_anna_dev` (not an approval Boolean); shared ANNA product/source audio module list, separates private runtime copy files from source compile. W4 real guarded fallback header (runtime ESS unavailable until proper review), not a dummy vendor file. Release `lineage_anna` retains original board/product/audio requirements and gate.py via release-build.sh. No installation command. Compile output is not an install candidate. Offline Android build wrapper uses actual Lineage 22.2 three-part lunch implementation without roomservice auto-sync; source review found the old two-part lunch invalid. Actual m still not exercised.
- One Kbuild implementation (tools/kernel/build_kernel.sh) with reference, diagnostic, dap and config/dtbs/objects/vmlinux targets. Legacy wrappers delegate. Ordered tracked patches, deterministic local downstream commit and source tree, config, toolchain SHA/version, hashes. DAP verifies actual ESS/SEC MI2S Kconfig plus DT structure; stock/electrical checks remain separate and do not stop offline compilation. No Image.gz-dtb/boot/recovery/OTA packaging by this recipe.
- Public component CI syntax only; optional manually dispatched trusted environment requires explicit provisioning and both enable flags. No managed runner enabled or registered. Local actual builds on WSL are the compiler evidence.
- Host sync guard checks actual root-distro VHD physical capacity via Windows registry/PSDrive, plus Linux filesystem. Partial sync protects modified downstream projects (tested against actual patched LGE project). No destructive sync, WSL move, delete, memory/swap change, or device access.

## Actual WSL observations

| Resource | Measured |
|---|---|
| Windows CPU / physical RAM | 16 logical CPUs / 68,337,582,080 B (~63.64 GiB) |
| WSL | Ubuntu 24.04, WSL2 2.5.9, Linux 6.6.87.2 |
| WSL RAM / swap | 31 GiB / 8 GiB |
| Root ext4 virtual | 1007 GiB total, 902 GiB available after W1/W2 builds |
| D: physical | 595.66 GiB initial, 585.42 GiB subsequent; ST8000DM004-2CX188 SATA HDD |
| C: physical / VHD | 158.77 GiB initial, 266.60 GiB subsequent; guard at sync time 281297661952 B (~262 GiB); Ubuntu VHD on C: |
| Source/output test | five Android component projects + metadata ~67 MiB; full linked W2 Kbuild out ~1.9 GiB, not Android checkout/build peak |

Recommend dedicated Linux ext4-backed workspace with >=400 GB free physical backing at minimum; prefer >=600 GB SSD. D: is HDD, usable for capacity if authorized but not equivalent to SSD performance. Do not use /mnt/d directly. Options: obtain SSD free space or explicitly authorize a separate WSL build distro/VHD on D: (preserve existing Ubuntu). Proposed 48 GiB RAM / 16 GiB swap only after approval; initial JOBS=6 Android, JOBS=8 kernel. Actual Android peak disk/RAM unknown. No system changes.

## Actual Kbuild results

Toolchain kernel upstream d06f8fdaba1f951e917c71965605dd3fd4dc8734, Clang 12.0.5/54220fd601050b350b2af7adc913089ebf0e7aed, GCC64 5e030eafe024784a73cdf47e6936ac0dbfc763dc, GCC32 111258a10e017f067b27e6cfcea7619d753f3309. Existing F user-space dependencies reused without system install. ARM32 vDSO linked using actual GCC layout.

| Attempt | Result | Evidence |
|---|---|---|
| dap-01, dap-02 | BLOCKED | Real DTBs compiled; output path then shell quoting errors fixed, not counted as passes |
| dap-03 (441be00) | BUILD_VERIFIED | 8 DTBs, actual AArch64 msm8996.o and es9218.o, 8 structural checks; hashes 11/11 |
| diag-01 (441be00) | BUILD_VERIFIED | 8 DTBs and AArch64 msm8996.o, ESS/SEC MI2S disabled; hashes 10/10 |
| dap-vmlinux-01 (441be00) | BLOCKED | Actual full compile reached final link; original eight missing display functions reproduced |
| reference-01 (e34d76b) | BUILD_VERIFIED | Real V20 reference DTBs 22/22; no ANNA or full link claim |
| w2-dap-vmlinux-02 | BUILD_VERIFIED | Clean W1 recipe with exact W2 patches/config; final AArch64 ELF EXEC, 8 DTBs, 10/10 hashes, all 8 display symbols defined |

W1 3-patch downstream commit `4f006facee14adf14c7eb759445e4f7a50c15742` (both profiles). DAP config `7795824beb3d76c180dd56df5bb2fae8c7b525c80ef82cbe34e4d6d19759c8f8`; diagnostic `210a85331af4df32a829ea8f7035a5101a2a5b69b6f73a2964378056698f221d`. Actual objects:
- dap msm8996.o `7be1d52542a295b3bf9cdcc56a7c2ce68d1bc50589b20fbf0cacc2f0225eed41`
- dap es9218.o `1e869c593fd798fdc524b17338ea4dc8c442207e55e39f01e0060d66b6f526b2`
- diagnostic msm8996.o `18f24709abe840b1a55af3faf379e01af458d341511248d65f41075b4bd275d7`
- reference resolved config `bf1eb7ce0665df35261f3d8f0b17303be6d1eca0d66319eece19a2de6c67f911`
- dap/diagnostic logs SHA256 respectively `cc5c341e723ce7f3ab2681e26535c21e7801508c35a8215495aec5e148c31550`, `e4e19936a0530fdfc51d07f078546f64c441dbd252d5eab5350be37bec018892`. Failed original full link log `1fe5ccc4cd09159deb516d8a093f2ebd0f96dadab540ca4ad05b1ddba3d8e52e`.

### W1 + W2 fresh full build (local composition, not merged)

W2 exact branch inspected `345c962514040ab2335c06b9a6fe3d3aea0824fb`. Local scratch worktree from W1 `0f10950f1d61a92b902601dabf740948c60e63f0`; imported W2's kernel/anna/candidates, anna-selection.config, anna-audio.config, and tools/kernel/dtb_audio_gate.py; extended series with candidates/0004-anna-main-panel-pm.patch, 0005-anna-es9218-chip-id.patch, 0006-anna-sec-mi2s-sleep-bias.patch in that order. No W2 branch or shared main changed. Initial scratch append command lost newlines due Windows shell quoting, corrected in clean local composition commit `ddb9123a8f626875178e1c4d469b17335a75f08d`, tree `4e8909554c9151f3b42f94903ca1d56f19254c77`.

Ran common dap/vmlinux recipe with JOBS=8 in fresh output. Local kernel downstream `aa3e80ead5fa050d8465e8df4f89a1114323c48f`, tree `89e8008a1951f07040f45d3895d1a4448072b939` (exact W2 independent tree); W2's own downstream commit de1a7765e8716d5a0f005418b8ef3e7ff0261117 has different commit metadata. Same resolved config SHA256 `1f084721377bd39830405cb7b8f7abf6ff1192cbab570d9ba5dcd25771af0f21`. W1 vmlinux SHA256 `edbb94be7f8d89312e23fc9e3cf833c21709442541a3260d3cb0df201f6ff95b`, build.log `002077d82a874ba52a6d3c799e9ec9acfccdeca6b9fc2b62179ee4d313843045`. ELF64 little endian EXEC AArch64 entry 0xffffff8008080000; nm confirms all eight genuine text symbols exactly as W2. Full 10-artifact hash replay passed, clean source tree. Independent W2 ELF hash differs; source/config reproducibility is demonstrated, byte-for-byte vmlinux reproduction is NOT claimed. Local absolute paths, debug metadata and commit identity can differ.

W3 remains BLOCKED: SPMI provider/controller differences and actual thermal/charging policy unresolved. W0 boot/install BLOCKED. No flashable or appended DTB package or device operations. **M integration must resolve overlapping W1/W2 tools/kernel/build_kernel.sh in favor of W1's common CLI and retain W2 source patches/config/DT checks; extend ordered series exactly as tested.** W1 branch itself intentionally keeps the original three-patch baseline; the six-patch full build is the explicitly recorded scratch composition, not a claim that W1 alone links.

## Actual Android source checkout and W4 replay

Real partial repo checkout: five projects synced and their upstream SHA verified (twice across fresh repo init). Paths/SHAs:
- device/lge/msm8996-common 45e3845fa4a663ee2ad9548fc590876a864ed3df
- device/lge/v20-common 587a3fe64b091fea2040a9611563c997daf8726f
- hardware/lge 9f89fe0e8b193ae8b8fce99e56bb3f53ab012696
- hardware/qcom-caf/msm8996/audio 560c079979144611f90e32f5a7485e631ef022c9
- hardware/sony/timekeep 5344c87a1e21dc09a70dd9ac5ce6f020003c0f43

Actual W1 device snapshot from e34d76b: tree `a24caedfdff99a5c1cec80964d4cb2cdd0c14d39`, ordinary local Git commit `883ae27bb7fa3e0d93a8c6295e3f3b65c4895e88`, clean. Derived device-only commit is recreated by prepare-device.sh, not a remotely fetchable fork.

W4 exact branch `0e189d433a0099e452f7c747270a194bb554d57d` checked out separately. Its apply_w4_sources.py replayed all six ordinary commits in the actual partial Android checkout:
- CAF `23c907920f8069e76fbe61b1071245cc9f90e72c`, tree `039072aec93ae6278bfcdc7bf154d71e003127e1`.
- LGE `0865ecf1e62e75b13282e4eea5529b48bfa79fbd`, tree `74b6f8df14068fe2e2ea74386c540cda4a758d3c`.

Both clean, exact W4 lock match. Re-executed W4 actual-source host backend and endpoint regression tests: reproduced original R1-A01/A02, corrected index 3/SLIM_6_RX, packed/padded transitions, failed write, reroute, overlap, last close, apply failure/retry and speaker-first bypass passed. Not full Android HAL compilation. Full source checkout missing; W1 build.sh audio correctly reported this real missing input, not an approval error. No private vendor placeholders or review Boolean created.

## Verification and handoff

On code commit e34d76b: static validator PASS, main tests 71/71 (new Make lane separation test; previous test adjusted to verify actual source-product inclusion and no private copies), infra 5/5 on preceding code, audio 12/12 on preceding code, shell syntax / git diff --check PASS. Release build denied absent M-approved profile as intended. Full sync denied on actual physical backing capacity; partial sync on W4-patched source denied to preserve exact commits. No raw logs, proprietary blobs or binary outputs published. CI static checks are not actual compiler evidence.

[docs/BUILD.md](../../docs/BUILD.md) is the common W2/W4/W5 procedure. W2: preserve actual patch/config and merge with W1 recipe as above; import exact local downstream commit into Android kernel project and commit resolved config as the actual Android defconfig. W4: replay source commits, not old textual transformer; retain guarded unreviewed fallback. W5: real board-development.mk/product-development.mk and source/module/package/header/VINTF/SELinux/vendor closure. Do not rely on release-only D dac_plugin.h for W4 development module compile. Existing Q8 ACDB extraction and W4 source/input provenance remain required for real DAP runtime product. W5 must preserve Q8-specific calibration and no stock primary HAL fallback. Actual Android Make/Soong build and Android kernel flags/config equivalence after full sync are required next.

Full sync, complete resolved manifest, actual lunch, m audio modules, droid, full W5 vendor closure and Android runtime remain BLOCKED. Host and component build results do not authorize boot, recovery, flashing, unlock, downgrade, electrical/power/thermal testing, publication or release. W1 decisions: separate development product identity; no implicit runner enabling; local composition of W2 only for compile proof; preserve real upstream/replayed source projects; defer full sync until real physical capacity. No main/integration merge performed.
