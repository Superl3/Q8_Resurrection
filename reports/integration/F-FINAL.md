# F — Integrated bring-up handoff (S4)

Date: 2026-12-05 KST. Target: X800L / anna, LineageOS 22.2 (Android 15).
PR #9, integration/bringup. This is a development/review checkpoint, NOT a release or flashing authorization.

## Source and evidence baseline

- main baseline: `5630d137f0840e175a5a0065be1259c64c4ffa01`
- initial F baseline: `972c28c0eebe20671685a92b9bd1dbd8c4286091`
- S4 PR #10 exact evidence commit: `d616da3c13a13869284ed7a3af180e4ad5aa28ac`
- F seed/toolchain: `64f254265183609f5369e63e288ad24296068bd3`
- F S4 integration: `10de7a5cc1aeb524a31791690dcbc18304d9818c`
- F candidate/calibration: `be2c1cb5d91c51f6d1957aa26dde0453a10accf5`
- Kernel: `d06f8fdaba1f951e917c71965605dd3fd4dc8734`; Clang 12.0.5: `54220fd601050b350b2af7adc913089ebf0e7aed`; GCC64: `5e030eafe024784a73cdf47e6936ac0dbfc763dc`; GCC32: `111258a10e017f067b27e6cfcea7619d753f3309`. See SOURCE_LOCK for common/HAL pins.
- Historical GPL DTS source: shminer/android_kernel_lge_g5 at `88d0b6e4ed4b2540849da90c51eb776449bd2476`; exact file hashes in kernel/anna/candidates/source-blobs.json.
- X800L20a KDZ SHA-256: `ccbc51bd8a3db3b7b2b0df2f0dc212255417e976b09c1c29cdaba80c3075314d`. Primary static reference; X800L20j remains runtime reference. X800L10h is historical and provides actual IKCONFIG (20a does not). Neither stock Android version is the target OS.

S4 reports were reviewed and merged with their original commit preserved. All 8 S4 report checksum entries matched. S3/S4 geometry agrees for all 68 GPT rows, and partition names/sizes agree with live evidence. 48/51 partition images changed. Charger/regulator/CPR, boot chain and vendor changes preclude assuming older stock values or V20 equivalence. No private binary uploaded. S4 reports only were added to public allowlist.

## Actual results

| Scope | Status | Evidence |
|---|---|---|
| V20 reference kernel | BUILD_VERIFIED | pinned real cross-build: 22 DTBs, vmlinux, Image.gz-dtb |
| ANNA historical candidate DTBs | BUILD_VERIFIED | 8/8 direct DTC and actual Kbuild; repeat after hardware fragment identical |
| ANNA board kernel | BLOCKED | initial AOD compiler failure; subsequent actual vmlinux link failure |
| ANNA kernel DTB-to-stock comparison | STATIC_VERIFIED | 8/8 exact SoC/board tuple matches; strict audio gate rejects all, panel/power differences unresolved |
| Q8 audio seed and ACDB | STATIC_VERIFIED | actual extracted 6/6 seed files, 7/7 calibration hashes, copy destinations wired into candidate product |
| Audio host route policy | BUILD_VERIFIED (host only) | real C compile/execute; not Android HAL |
| Pinned HAL source anchors | STATIC_VERIFIED | 12 matched; no Android compile or runtime implication |
| ANNA Android product/manifest | BLOCKED | explicit missing board/product/audio approved inputs; no approved full manifest |
| Full Android/ROM, SELinux/VINTF | BLOCKED | no m/Soong build, no ROM output |
| Device boot, recovery, unlock, audio/runtime | NOT_EXERCISED | no device actions; unlock/recovery path remains BLOCKED |

Local tests after implementation: 70/70 main unit tests, 5/5 infra, 12/12 audio, 9/9 S4. Initial nine errors were missing Clang; resolved by pinning toolchain (64/64 at that earlier stage). PR CI on be2c1cb: bootloader offline 47387456309, audio 47387456215, fast validation 47387456353, device static 47387456475, bootstrap 47387457006, kernel 47387456450 all success. Component 47387456619 failed at missing approved full build inputs; not a ROM compile. Original gate explicitly reported absent M-approved build-profile.json and resolved.xml. The gate has not been bypassed.

## Build execution and evidence

WSL2 Ubuntu 24.04: 16 logical CPUs, 31 GiB RAM, 8 GiB swap. Initially 122.5 GiB free on physical backing C: (later approximately 112 GiB), despite approximately 922 GiB virtual ext4 free; D: approximately 612 GiB free. No WSL relocation, root changes, or full Android sync. Full checkout/build capacity and build profile must be reviewed before proceeding. Host dependencies locally unpacked, not installed system-wide: Bison 3.8.2, Flex 2.6.4, DTC 1.7.0, m4 1.4.19. Two stale apt 404s resolved via pinned base release packages. Old GCC wrapper needs Python 3 invocation; first V20 attempt selected host ld for vdso32 (armelf_linux_eabi failure), fixed by retaining real GCC directory layout. ARM32/ARM64 probe compile/link then succeeded.

Reference command entrypoint: `tools/build/reference-pinned.sh` (exact checkout/toolchain validation; see its usage and docs/BUILD.md). Candidate commands and input patch/config described in kernel/anna/candidates/README.md. Applied historical GPL board files to pinned 4.4.302 scratch worktree, preserving provenance, using existing 4.4 common camera/MTP structure, aligning unit address spelling and battery node location without inventing electrical values, and adding ESS phandle. Real Kconfig resolution and `make dtbs` succeeded twice. Actual `make vmlinux` attempted twice.

First compile failed at mdss_mdp_overlay.c (SKIP_ROI_SIZE undeclared) because default AOD expects H1/ELSA/LUCYE assumptions. Candidate hardware fragment disables optional AOD per project scope and enables stock-10h-evidenced touch SW49407, LM3697, QPNP ADC/thermal and embedded battery driver switches. Resolved Kconfig require check passed; unmet HDMI codec dependency warning remains. No guessed ROI size or foreign board macro.

Second vmlinux reached final link but failed with undefined references: lge_panel_power_on/off, mdss_dsi_panel_power_on/off, mdss_dsi_panel_reset, mdss_dsi_ctrl_shutdown, mdss_dsi_panel_on/off. Actual kernel source has board-specific implementations under lge/h1, hplus and lucye; current display Kbuild has no ANNA selection. B/M must implement/reuse the correct ANNA panel lifecycle against stock evidence. Do not force H1/ELSA/LUCYE or stub power/reset functions. No successful ANNA vmlinux or boot image claimed.

### Artifact SHA-256

| Artifact | SHA-256 |
|---|---|
| V20 Image.gz-dtb (19,549,572 B) | aad2e0f548fff71b3c2113295e94facf7818e49dd254fdc50116919b5d15f180 |
| V20 resolved config | 470590a402a8917cf28cb17bd02d94417815a1e089eb4b7648b49cdd726fcae1 |
| V20 DTB hash manifest (relative paths) | a4610dd3cb7fa2beede18963654b79d60842f56e388c3bc1cbd1f1a207bc90cb |
| V20 artifact manifest | f80448cb3934fad7bcf2e7487dff409229de119fa30261bd9d81e2325c298c8a |
| V20 build log | 5993edcbd5232a92928fb2aed872b1f38fe12edf974b69fbc19ccaf607a2f4a0 |
| Candidate DTS patch (normalized whitespace) | 700eb3b35e5709c3d74b126e9276fdec22b78e698e5198d1c164a31899c764ba |
| Candidate initial config | 2ced4173a78b070030a9d1c6b871df4e922cbbe53f6b4f99a6b4f84167fb1d26 |
| Candidate v2 resolved config | 7795824beb3d76c180dd56df5bb2fae8c7b525c80ef82cbe34e4d6d19759c8f8 |
| Candidate v2 DTB manifest | 66d1d37f55bbbaf8a11fd3d3a6a3e20c1ec60e3c0024c87c18efe0408fa92453 |
| First vmlinux failure log | 325f351618bdd8003c5e945b067e7ba63f9b3e32d4468764813a2c3331c38693 |
| Second vmlinux failure log | 380c3d74b401204ee967f2c228478cc09c68c8f7bfb4a3d2f4d091d0f5f22526 |
| Historical 6-file seed audit JSON | ccdde3a1411a9c6dfeb5f55d3168ca9b6d5e376e9328a6cb15eee6eb9534c011 |
| 7-file Q8 calibration audit JSON | 3064fca589e1d445bf88e49eb6190107a13ad36efdf00dd1ed023a097d5abace |
| Host route policy executable | 24d5c5c0622c61bd4112d66cf276d3813586c348c9ae51c0303e0cdb56e4b4fb |

Eight individual DTB hashes, matching stock tuples and raw comparison results are in kernel/anna/candidates/stock-comparison.json. v2 hashes equal initial candidate hashes. Raw artifacts/logs remain in private WSL workspace `~/q8-f-bringup/results/` (reference-clang-v2 and anna-kbuild-candidate). Manifests/logs containing local paths remain private. No flashable images released.

## S4-specific audio and hardware assessment

20a platform/policy matches normalized captured 20j evidence; mixer DMIC delta remains. 20a-to-pinned-V20 audit: 575 vs 548 mixer paths, 483 vs 450 controls, 32 stock-only and 5 V20-only paths, 88 changed shared paths, 33 stock-only controls, seven ESS backend differences; PCM mapping equality but different default sequence. Stock policy does not satisfy modern has_direct_rates helper. S2 runtime evidence is not proof of physical DAC clock. 20a vendor/etc lacks audio_effects.xml, audio_tuning_mixer.txt and listen_platform_info.xml (last in system/etc); pinned common files must be reviewed, not blindly substituted.

Added exact 20a seed/calibration audit and candidate product copy wiring for all seven verified Q8 ACDB files. No V20 calibration substitute; all seven differ from V20. .acdb blocked from public repository. Vendor input gate validates calibration hashes. This does not establish Android 15 ELF/DSP compatibility or working playback. D route policy host binary compiled and ran; source transform check found 12 exact anchors but was not applied to a complete Android build. The seven-file route review, selected controls, safe gain/mute and actual policy compilation remain unapproved.

All eight candidate DTBs match 20a stock tuples. Strict existing audio gate still rejects all: TLMM node unit address spelling differs (@01010000 vs @1010000), affecting pinctrl and DAC GPIO provider paths. Numeric comparison on inspected rev0/a supports matching args and SD0/SD1, not electrical equivalence or permission to relax gate. Selected physical board is unresolved. Per raw path comparison: panel 24 stock-only, 61 candidate-only, 24 common (10 property differences); power 4 stock-only, 5 candidate-only, 140 common (106 raw property differences, including possible phandle renumbering). No all-board electrical equivalence claim.

## Independent review required

- B/M: validate the source-based ANNA board implementation and exact 20a/20j SW49407 panel lifecycle and power sequencing; resolve linker failures without selecting a foreign machine. Review strict provider/path semantics and actual board selection; preserve thermal and charging safety.
- C: turn gated product and BoardConfig into approved real build inputs; resolve non-Treble/no dedicated vendor layout and ELF dependency closure (720 matched ELF dependency sets differ between 10h and 20a). Review reuse of common source rather than duplication and board-specific configuration rather than bulk inheritance. No reviewed board/product/audio makefiles or complete Android build yet.
- D: review seven-file route contract and actual OEM control values, safely integrate the verified ACDB files; reconcile missing stock file paths and V20 differences, run full HAL/DAC service compile, SELinux/VINTF validation and later safe runtime tests.
- E/M: approve immutable resolved manifest, toolchain profile, and sufficiently large Linux filesystem backed by actual available storage; run Android build after board/link and vendor gates are satisfied. WSL migration/expansion was not performed.
- A/M: complete bootloader/unlock/recovery assessment for the exact 20j device. Geometry match does not establish signature/rollback safety or installability.
- Independent GPT-6 Pro review should inspect source pins, actual build wiring (candidate patch vs production path), test evidence, any excessive gating/duplication, ABI/calibration/power correctness, copyright/provenance, and boot feasibility before authorizing further integration.

Decisions made in F: historical GPL candidate rather than stock decompiled source, AOD disabled for initial target, 20a calibration selected for private audited extraction, no implicit approval of vendor/board contracts. Candidate configs are not final defconfigs. No main merge, no device reads/writes or flashing, no gate bypass, no fabricated vendor blobs, and no release determination. F is complete as an evidence handoff only; first bootable Android 15 build remains BLOCKED.
