# W2/W3: genuine ANNA kernel bring-up

Date: 2026-12-05 KST. Base: `d230a48c569d28e6715d0af0188471b55a0ba300` (integration/bringup).
Audit: R1 PR #11, `def568d28ae9a4bd1f7451cab98d070db901d33f`, R1-K01 through K05.
Branch: `rework/w2-kernel`.

## Decision

- W2: **BUILD_VERIFIED** — actual ANNA vmlinux, unappended Image.gz and eight individual ANNA DTBs compiled in a fresh worktree of pinned 4.4.302; all eight previously missing display functions have a real text symbol.
- W3: **BLOCKED** — charger/thermal policy not ported; SPMI controller/provider differences unresolved. No flashable image, installation approval, hardware safety or functional claim.
- On-device boot, panel, touch, DAC, thermal, battery and charging tests: **NOT_EXERCISED**. No device access or writes.
- Candidate uses historical GPL ANNA source, not exact X800L20a OEM kernel source. Exact X800L20j boot feasibility remains outside this branch.

## Display link and main-screen PM

F's unresolved symbols were not replaced with stubs. The pinned tree already has genuine HPLUS power, reset, shutdown, panel-on and panel-off implementations under drivers/video/fbdev/msm/lge/hplus. Historical ANNA configuration supports HPLUS selection. Enable CONFIG_LGE_DISPLAY_HPLUS_COMMON with the ANNA selection, not a foreign machine macro.

Initial HPLUS compile exposed a real display_on_cmds member dependency on BL_EXTENDED. 0004 retains the actual main panel DCS display-on command parsing and transfer for ANNA with extended backlight off. Non-AOD main-panel on/off emits U3/U0 notifications after the DCS sequence, using shared touch notification constants consumed by SW49407. Existing AOD behavior is not substituted for main-screen PM. This is a source and build result, not a suspend/resume functional result. The panel timing/power sequence remains a W3 review requirement.

Both defining HPLUS object files were independently inspected with nm. The following eight text symbols occur exactly once each in the linked ANNA ELF:

```
ffffff8008459b04 T mdss_dsi_ctrl_shutdown
ffffff8008459c50 T lge_panel_power_off
ffffff8008459ef8 T lge_panel_power_on
ffffff800845a0cc T mdss_dsi_panel_power_on
ffffff800845a1f4 T mdss_dsi_panel_power_off
ffffff800845a28c T mdss_dsi_panel_reset
ffffff800845a5f0 T mdss_dsi_panel_on
ffffff800845a77c T mdss_dsi_panel_off
```

ELF header: ELF64 little-endian, EXEC, AArch64, entry 0xffffff8008080000. gzip integrity check passed. First repaired incremental build succeeded before the bias patch; final fresh build below includes the bias patch.

## ES9218 identification

0005 keeps the actual board revision from lge_get_board_revno() as PCB information. ANNA enters the existing real ESS ID-reading power/reset sequence even when the board revision is not HW_REV_B. Signed I2C return values are checked; successful masked IDs 0xC0 and 0xC8 select the corresponding legacy silicon revision. Unknown IDs or exhausted I2C reads reject ANNA probe rather than assume silicon from the PCB or default B. Error unwinding lowers the relevant GPIOs and releases acquired resources. No silicon ID or board revision was observed on the physical phone; the pre-existing non-ANNA paths and other legacy codec lifecycle behavior are not a complete redesign. BUILD_VERIFIED only.

## DTB matching and pin correction

dtb_set_gate.py pairs by complete msm-id (2 cells), board-id (2 cells), pmic-id (4 cells), with exact stock file hashes from stock-comparison.json; duplicate, missing, foreign or hash-mismatched stock tuples are rejected. Never compare all candidates to one stock image. dtb_audio_gate.py compares provider compatibles, reg and bus geometry/ancestry, actual pinctrl subtrees including physical pins/function/drive/bias, and separately the referenced QPNP GPIO pin child electrical configuration. Numeric unit-address spelling and phandle renumbering alone are not mismatches.

All eight initial compiled candidate pinctrl sets differed from their own stock pair by an inherited bias-disable on sec_mi2s_sleep/config alongside bias-pull-down. 0006 deletes only that inherited contradictory property, preserving the stock-backed pull-down. The final eight pairs have matching compared pinctrl groups and GPIO pin-child configuration; **all eight still fail provider/controller comparison**. For example, SPMI first register window length is 0x1000 in stock versus 0xc000 in the 4.4 candidate; parent #address-cells/#size-cells and PMIC SID reg encoding differ. This could be a kernel binding evolution, not necessarily a physical wiring change. It is not approved, normalized away, or reverted to the old binding without driver-level proof.

| Candidate | Full tuple (msm, board, PMIC cells) | X800L20a stock DTB SHA256 | Remaining difference |
|---|---|---|---|
| msm8996-anna_kr_rev-0_v3-pmi8996.dtb | 0xf6, 0x30001, 0x308, 0x0, 0x20009, 0x10013, 0x0, 0x0 | bff58d4c02671bb9c367c811d0d0bfde35a1acd478406867103255576a042b66 | gpios |
| msm8996-anna_kr_rev-a_v3-pmi8996.dtb | 0xf6, 0x30001, 0x608, 0x0, 0x20009, 0x10013, 0x0, 0x0 | c45c0cdfdf997116d440c177ce0f8035b78ec4589a3fd8a878bc8afa89308565 | gpios |
| msm8996-anna_kr_rev-b_v3-pmi8996.dtb | 0xf6, 0x30001, 0x708, 0x0, 0x20009, 0x10013, 0x0, 0x0 | 89c0087ecf1ba7fb9288e92bd999f7d260b62241b6f5bc39e75df6625d4a29d6 | gpios |
| msm8996-anna_kr_rev-1.0_v3-pmi8996.dtb | 0xf6, 0x30001, 0xc08, 0x0, 0x20009, 0x10013, 0x0, 0x0 | 4ebbcd3b7a2d4cece936fdb06191f1ce823840733a5940062f1eb2bfb3f80bc4 | gpios |
| msm8996pro-anna_kr_rev-0-pmi8996.dtb | 0x131, 0x10000, 0x308, 0x0, 0x20009, 0x10013, 0x0, 0x0 | 3063cde1dcdcab54c1802e1726d1b00210bad1e874c4aef8a54860f02179db8c | gpios |
| msm8996pro-anna_kr_rev-a-pmi8996.dtb | 0x131, 0x10000, 0x608, 0x0, 0x20009, 0x10013, 0x0, 0x0 | a73a140f19f1cc1a1e420817d85f309275a67635de721bb8d19b86e42bf8b40d | gpios |
| msm8996pro-anna_kr_rev-b-pmi8996.dtb | 0x131, 0x10000, 0x708, 0x0, 0x20009, 0x10013, 0x0, 0x0 | 888662dd419d8bcc0fe94ab2db7ca4e3a48a61bbeaed59c10b4e7029f4c60935 | gpios |
| msm8996pro-anna_kr_rev-1.0-pmi8996.dtb | 0x131, 0x10000, 0xc08, 0x0, 0x20009, 0x10013, 0x0, 0x0 | 206c1f36a2897aad0ba2cb97f8460bfc5ca8adcb828172236b6ebef5315693d0 | gpios |

## R1-K03: charger and thermal — BLOCKED

X800L10h IKCONFIG enables CONFIG_LGE_PM_LGE_POWER_CLASS_CHARGING_CONTROLLER and CONFIG_LGE_PM_CHARGING_SCENARIO; the old separate CONFIG_LGE_PM_CHARGING_CONTROLLER and OTP VZW/Sprint flags are not enabled. Historical public source pinned to shminer/android_kernel_lge_g5 commit 88d0b6e4ed4b2540849da90c51eb776449bd2476 was inspected; verified Git blob IDs:
- drivers/soc/qcom/lge/lge_charging_scenario.c: 0b6c02e627fcedaaecbcebc457226168e20e3f2c
- drivers/soc/qcom/lge/lge_charging_scenario_v18.c: cb85b2f3401fa51f9144422c1c5764cc56a8a671
- drivers/soc/qcom/lge/power/lge_power_class_charging_controller.c: 4c816a8b8fe55fda447f495f12fc2ff604b2e8a5
- drivers/soc/qcom/lge/lge_monitor_thermal.c: f74e54fab4d9c05debfef843d1af3224c05f3690

The legacy controller's lge_monitor_batt_temp_work reads battery voltage and calls lge_monitor_batt_temp; the scenario state machine considers voltage, temperature and previous charging state. This is not equivalent to the 4.4 driver's static thresholds. Exact X800L20a kernel config was not established. Stock 20a and historical candidate expose fastchg-current-ma=3100, float-voltage-mv=4400, thermal-mitigation=<1500 700 600 0> and jeita-temp-hard-limit=0. These are observed DT properties, NOT newly approved operating limits.

In the selected 4.4 build CONFIG_QPNP_SMBCHARGER_EXTENSION and CONFIG_LGE_FIX_BATT_TEMP_READING are enabled. The legacy charging_controller and monitor-thermal nodes have no matching consumer. somc_chg_therm_get_dt can return success with a missing table and thermal_levels=0; optional missing temperature thresholds default to zero. The temperature-reading fix excludes the alternate IRQ-based handling. This is an unresolved semantic mismatch, not a missing numeric conversion.

dtb_power_gate.py checks the selected driver's known binding dependencies, table lengths, ordered signed temperature thresholds, unconsumed legacy nodes and disabled hard JEITA without ported policy. All eight final DTBs fail with the following issues:
- `legacy_policy_nodes_without_consumer`
- `jeita_hard_limit_disabled_without_ported_policy`
- `missing:somc,thermal-mitigation-usb-5v`
- `missing:somc,thermal-mitigation-usb-6v`
- `missing:somc,thermal-mitigation-usb-7v`
- `missing:somc,thermal-mitigation-usb-8v`
- `missing:somc,thermal-mitigation-usb-9v`
- `missing:somc,thermal-engine-fastchg-current`
- `missing:somc,fastchg-cold-threshold`
- `missing:somc,fastchg-cool-threshold`
- `missing:somc,fastchg-warm-threshold`
- `missing:somc,fastchg-hot-threshold`
- `missing:somc,fastchg-warm-current-ma`
- `missing:somc,fastchg-cool-current-ma`

No voltage, current, temperature or JEITA values were invented or changed. No safety workaround, legacy consumer replacement or complete charging-policy port is implemented. A safe port requires evidence of the correct ANNA policy/temperature sensing and compatible current/voltage control, state transitions, thermal mitigation, and JEITA/OTP interactions; then driver review and separately authorized device verification. Neither gate success nor build success would prove this.

## Reproducible source and build

The existing tools/kernel/build_kernel.sh now accepts the pinned ANNA candidate as an offline development profile, applies 0001–0006 in order (0003–0006 in candidates/), records exact source tree and deterministic downstream commit using the pinned parent timestamp and fixed author/committer, merges three fragments and requires ANNA config. It compiles unappended Image.gz, vmlinux and individual DTBs. Stock comparison is separate from compilation, always leaving install blocked. The downstream commit is locally reconstructed, not a published downstream fork.

```
kernel_base=d06f8fdaba1f951e917c71965605dd3fd4dc8734
kernel_tree=89e8008a1951f07040f45d3895d1a4448072b939
kernel_commit=de1a7765e8716d5a0f005418b8ef3e7ff0261117
```

Kernel: LineageOS/android_kernel_lge_msm8996. Clang 12.0.5 Android build 7284624 r416183b, commit 54220fd601050b350b2af7adc913089ebf0e7aed; GCC64 commit 5e030eafe024784a73cdf47e6936ac0dbfc763dc; GCC32 commit 111258a10e017f067b27e6cfcea7619d753f3309. GNU ld 2.27.0.20170315. KBUILD_BUILD_TIMESTAMP is pinned to Fri, 18 Sep 2026 04:34:40 +0000; fixed user/host/version/locale. Actual input hashes and toolchain identities recorded:

```
b2ce016755bddbab76549895bca07b1dc8d14a3e315b8b3567097fef04eadae1  clang
54220fd601050b350b2af7adc913089ebf0e7aed
d6feb5d499457af0e4ed41d45e008e61dc69a6b644940686703f2e8386461049  aarch64-linux-android-gcc
5e030eafe024784a73cdf47e6936ac0dbfc763dc
2a663de4ce3d702fe3f2a0de48cac366be676f850c2f5732d9cc2e4acb9335e2  aarch64-linux-android-ld
5e030eafe024784a73cdf47e6936ac0dbfc763dc
d6feb5d499457af0e4ed41d45e008e61dc69a6b644940686703f2e8386461049  arm-linux-androideabi-gcc
111258a10e017f067b27e6cfcea7619d753f3309
ba08b7178cf4c0f9cbe0f5457500c715123ae309806c03a27691d02ca87eb5e8  arm-linux-androideabi-ld
111258a10e017f067b27e6cfcea7619d753f3309
063bfdc7d81c2fb0f71954de72098a10b1da2d70c59b6c05ff11c63a515ce6bd  0001-anna-board-selection.patch
8cfec9032407fb48b935cf186191fd844b5c66f43fcfc19370248d64ef159d84  0002-anna-es9218-of-binding.patch
700eb3b35e5709c3d74b126e9276fdec22b78e698e5198d1c164a31899c764ba  0003-x800l-historical-dts-candidate.patch
617d031e182508f13a7304982093f0c9e9cb4b983a40d3b9397d7f90d8c43300  0004-anna-main-panel-pm.patch
48ccd3966363a1dcfe1ee1578ffc6adcbf2450c6f14c7a22964ab759ab25b2e5  0005-anna-es9218-chip-id.patch
c5ec77d3a728af230958cf1ea600083a9f8dce9aa9d282a25624ed67feaca4c0  0006-anna-sec-mi2s-sleep-bias.patch
d5d1bd5e1229628ec4564766231f7f04735ade862051cc8d811bc7bbf0842c1a  anna-selection.config
7abe843af0ae7f144e26c5ce723e3f7740b772bbdb4ea1241834fddf71898ca5  anna-audio.config
5b5802cfee6f744711f5e2efc4c6bff68d116b054b3908e66b150af343a075f9  hardware-candidate.config
b2ce016755bddbab76549895bca07b1dc8d14a3e315b8b3567097fef04eadae1  clang
700eb3b35e5709c3d74b126e9276fdec22b78e698e5198d1c164a31899c764ba  0003-x800l-historical-dts-candidate.patch
5b5802cfee6f744711f5e2efc4c6bff68d116b054b3908e66b150af343a075f9  hardware-candidate.config
```

Fresh build artifacts (relative paths, SHA256):
```
1f084721377bd39830405cb7b8f7abf6ff1192cbab570d9ba5dcd25771af0f21  resolved.config
aa36b45773aa241700cb742370823e79756703c711fec0c435e57b19446110a6  kbuild/vmlinux
6a4a83dda2fc0b93d6b460c6f0b6605582ab2202b12520b9a1d4d21175d48202  kbuild/arch/arm64/boot/Image.gz
0269e09a90f045a5adba1c34f309fad1fb65665d099868426a5fd376fb8548a8  kbuild/arch/arm64/boot/dts/msm8996-anna_kr_rev-0_v3-pmi8996.dtb
f471063b852104287ffe9b04beabe3ef15723423f178bd6c7d1f8535ee236bfe  kbuild/arch/arm64/boot/dts/msm8996-anna_kr_rev-1.0_v3-pmi8996.dtb
86c89fb28247b963fa26db94db087a77ae741993a2ceae6b39b8fb93d6bd2cf6  kbuild/arch/arm64/boot/dts/msm8996-anna_kr_rev-a_v3-pmi8996.dtb
1116672813658affb60f213b8cb6c514318cc2da5939167ba1ca3343a2e3250f  kbuild/arch/arm64/boot/dts/msm8996-anna_kr_rev-b_v3-pmi8996.dtb
620772e6c6cdeb7ed910a3fa6dcb6363a8f90720d77491eabdc7923bc61e8f45  kbuild/arch/arm64/boot/dts/msm8996pro-anna_kr_rev-0-pmi8996.dtb
764ab75a290453a47aa9535b9be2df3a8902c22e7903f94150137f4ebbad0a28  kbuild/arch/arm64/boot/dts/msm8996pro-anna_kr_rev-1.0-pmi8996.dtb
15fd99f88757ad127fac4a0db112f11452aa9e1ece4bb1309ef9e74497a40d23  kbuild/arch/arm64/boot/dts/msm8996pro-anna_kr_rev-a-pmi8996.dtb
3df1416cd33f8c6187cbb324dd5ac7ceb0ddd0926ead175b04ef3c7086944286  kbuild/arch/arm64/boot/dts/msm8996pro-anna_kr_rev-b-pmi8996.dtb
```

Artifacts and detailed build/gate logs are retained privately in the WSL workspace q8-w2-w3/final-build; only hashes and source code are committed. vmlinux approx 221 MiB; Image.gz approx 9.2 MiB. The earlier repaired incremental build and final fresh build establish link success; bit-identical independent full-build output is not claimed (source tree and build paths changed).

## Validation

- Fresh pinned ANNA worktree: BUILD_VERIFIED, eight DTBs, vmlinux, Image.gz, eight symbols each exactly once, genuine two HPLUS objects.
- ELF and gzip integrity: STATIC_VERIFIED.
- DTB comparison and missing-policy regression tests: 18/18 PASS; kernel tool tests: 5/5 PASS. Full tests discovery: 78/78 PASS (pinned Clang on PATH); scaffold check: 23 required files present.
- Audio DTB set: 8/8 matched to correct stock tuple; 8/8 BLOCKED for remaining provider differences.
- Power gate: 8/8 BLOCKED.
- Physical board selection, boot, display/touch behavior, audio, CPR, regulator and charging safety: NOT_EXERCISED or BLOCKED.
- No independent device test, flash authorization, boot image, V20 substitution or proprietary payload.

## Publishing scope

The existing GitHub workflow is unchanged because the available repository OAuth credential lacks workflow-write scope. W2 patches 0004 and 0005 are kept in candidates/ with 0003 and 0006; their bytes and application order are unchanged from the fresh local build. Existing CI still checks the staging patch pair and offline tests; full ANNA Kbuild was verified locally, not in GitHub Actions.

## Handoff

W1 may consume the pinned development patch series and actual compile result, not treat this candidate as installable. W3 remains open for SPMI binding translation, panel/power/regulator review and ANNA-specific charging-policy port. W0 boot feasibility remains independent. Retain the separate status levels; do not merge to main as an install-ready kernel.


## W3 continuation: stock OTP identification and guarded build (2026-12-05)

This section supersedes the W3 status and default development patch sequence above. Earlier W2 hashes describe the historical PR #14 snapshot 345c962514040ab2335c06b9a6fe3d3aea0824fb, not this new guarded build.

### Stock X800L20a policy evidence

Read-only local analysis of the exact X800L20a boot partition: legacy LZ4 blocks decoded to an ARM64 Image, with decompressed-size trailer and first appended FDT checked. The reproducible extractor `tools/kernel/stock_otp_evidence.py` verifies pinned hashes and emits metadata only. Evidence:

```json
{
  "status": "STATIC_VERIFIED",
  "scope": "table and log fingerprint only",
  "boot_sha256": "96e3cd1c8dcb62bddcc9ef620d74a0252b0b060d2fe4d20424a4af8a93a3e65a",
  "payload_sha256": "3dcc4bcf9f55c0665c0dd03bbb02a56813c4b48a69e9fccd1fc806ae372c1842",
  "image_sha256": "09bddf950eaaa593fc65604376aa6d28e4aa980e57f90d1a7a77aeef40e77596",
  "image_bytes": 25478048,
  "lz4_trailer_offset": 12965617,
  "first_appended_fdt_offset": 12965621,
  "table_matches": {
    "v18_kr": {
      "offset": 15655824,
      "count": 1
    },
    "v18_sprint": {
      "offset": -1,
      "count": 0
    },
    "basic_kr": {
      "offset": -1,
      "count": 0
    },
    "basic_sprint": {
      "offset": -1,
      "count": 0
    }
  },
  "v18_log_offset": 20895050,
  "ikconfig_present": false
}
```

The 84-byte Korean V1.8 table (seven ranges) occurs exactly once; the V1.8 log fingerprint also matches. The tested basic KR, basic Sprint and V1.8 Sprint table variants do not match. Full 20a IKCONFIG is absent; do not use the 10h configuration to infer the 20a charging variant. This identifies the policy family, not full source/binary equivalence. The GPL oracle comes from shminer/android_kernel_lge_g5@88d0b6e4ed4b2540849da90c51eb776449bd2476, original V1.8 C blob cb85b2f3401fa51f9144422c1c5764cc56a8a671 and header f22a10830870a9e47a4a59a0c60fc681dd5e4627 (unchanged fixtures, provenance in tests/fixtures/anna_otp/README.md).

0007 ports the stateful decision core to per-instance C state: temperature bands, hysteresis, voltage-dependent transitions, charger history, current and disable requests. Host differential harness compiles the actual applied header and original GPL C with a minimal logging/header compatibility shim. Boundary matrix and deterministic sequence give 272032 identical comparisons (OTP_ORACLE_PASS). This is host policy correctness only; not a linked or executed kernel charging controller. No new invented temperature/current/voltage settings. The actuator must independently enforce actual battery/charger constraints and compose current votes; policy-output equivalence alone does not guarantee safe charging.

### SPMI and GPIO review

`dtb_spmi_review.py` matches each of the eight compiled DTBs to its own stock tuple and manifest hash. All eight pass static GPIO address review, all eight remain hardware BLOCKED. The 4.4 SPMI binding uses a two-cell USID address and the qcom,spmi-pmic MFD parent, rather than the legacy one-cell SID. Controller MMIO base, EE/channel, PMIC USID, peripheral register offsets, pin flags and child properties match. Core resource size changes from 0x1000 to 0xc00 at 0x400f000: the pinned v2/v3 driver uses 0x800 + 4*n and derives 256 entries from the latter resource size. This explains the address geometry; it does not prove the runtime arbiter version or APID map/ownership. Legacy summary interrupt flags 0 versus candidate 4 and absent versus 511 reserved channel remain unresolved, as does peripheral interrupt binding translation. Raw audio gate continues to fail GPIO provider equivalence; no override or promotion. Physical GPIO identity is not proof of electrical or functional correctness.

| Candidate | Address | Hardware |
|---|---|---|
| msm8996-anna_kr_rev-0_v3-pmi8996.dtb | STATIC_VERIFIED | BLOCKED |
| msm8996-anna_kr_rev-a_v3-pmi8996.dtb | STATIC_VERIFIED | BLOCKED |
| msm8996-anna_kr_rev-b_v3-pmi8996.dtb | STATIC_VERIFIED | BLOCKED |
| msm8996-anna_kr_rev-1.0_v3-pmi8996.dtb | STATIC_VERIFIED | BLOCKED |
| msm8996pro-anna_kr_rev-0-pmi8996.dtb | STATIC_VERIFIED | BLOCKED |
| msm8996pro-anna_kr_rev-a-pmi8996.dtb | STATIC_VERIFIED | BLOCKED |
| msm8996pro-anna_kr_rev-b-pmi8996.dtb | STATIC_VERIFIED | BLOCKED |
| msm8996pro-anna_kr_rev-1.0-pmi8996.dtb | STATIC_VERIFIED | BLOCKED |

### Charging integration boundary

0008 explicitly refuses ANNA main SMBCHG probe with -EOPNOTSUPP before register access or worker/votable allocation. It is a development guard, NOT the missing charger driver, NOT a claim that charging hardware is disabled, and NOT an install safety mechanism. Bootloader state and parallel SMB1351 may still enable current. The previous W2 build is preserved separately. The default anna profile now applies 0001 through 0008; other reference profiles are unchanged. The guard string is present in actual linked vmlinux. The stock legacy LG charge controller and monitor-thermal still lack appropriate consumers; power binding gate remains BLOCKED for all eight. Do not substitute SoMC tables, alter JEITA protection, or lift the guard before completing the actual actuator and review.

Read-only inspection of 20a system image confirmed thermal-engine configuration files: /etc/thermal-engine-8996.conf is non-plaintext; /etc/thermal-engine-default.conf contains CPU shutdown monitors; /vendor/etc/thermal-engine.conf is a default placeholder. Device-specific thermal policy remains unestablished; no proprietary contents committed.

Remaining integration: checked/valid fuel-gauge samples and unit conversion, state lifetime and locking, charge-enable/current vote composition with battery/charger bounds, coordinated main and parallel SMB1351, thermal mitigation and JEITA semantics, delayed work cancellation/suspend/resume, safe failure and recovery. Review IRQ/APID ownership, panel and regulator differences. No device access or installation approval.

### Fresh guarded ANNA build

Same pinned Clang/GCC toolchain and configuration as W2. Clean full Kbuild completed with genuine HPLUS objects and all eight required symbols. ELF64 AArch64 header and gzip integrity verified; guard string verified in ELF. Config and all eight individual DTBs have identical SHA256 to W2. No appended DTB or boot/recovery package. Local full build only, no independent bit-identical rebuild claim. Source lock:

```
kernel_base=d06f8fdaba1f951e917c71965605dd3fd4dc8734
kernel_tree=80824df6dbaa643597cc3abf02cafcd0270a3a09
kernel_commit=e69ccea0996a68528ebd54b5b7cd6392464ebc4a
```

New patch SHA256:

```
332565e5cf55c070d95b51af3fe4cb30dd4b6310f803b4a9957c9c83042d5cbb  0007-anna-otp-v18-core.patch
4851231df7f35b25a2b8eb75715ae0ddaf2ce7fc2a1f18e3e21161d12140a6e1  0008-anna-reject-unported-charger.patch
```

Artifact SHA256 (relative to guarded output):

```
1f084721377bd39830405cb7b8f7abf6ff1192cbab570d9ba5dcd25771af0f21  resolved.config
741f0eecb2d7cf2dbf8e1c625d3531053e7c5d019bf9262eb8e63b99e7b63fb4  kbuild/vmlinux
360432eca04fe22425b3453791548af2354b397146597dd24fe3404aeb7ce93a  kbuild/arch/arm64/boot/Image.gz
0269e09a90f045a5adba1c34f309fad1fb65665d099868426a5fd376fb8548a8  kbuild/arch/arm64/boot/dts/msm8996-anna_kr_rev-0_v3-pmi8996.dtb
f471063b852104287ffe9b04beabe3ef15723423f178bd6c7d1f8535ee236bfe  kbuild/arch/arm64/boot/dts/msm8996-anna_kr_rev-1.0_v3-pmi8996.dtb
86c89fb28247b963fa26db94db087a77ae741993a2ceae6b39b8fb93d6bd2cf6  kbuild/arch/arm64/boot/dts/msm8996-anna_kr_rev-a_v3-pmi8996.dtb
1116672813658affb60f213b8cb6c514318cc2da5939167ba1ca3343a2e3250f  kbuild/arch/arm64/boot/dts/msm8996-anna_kr_rev-b_v3-pmi8996.dtb
620772e6c6cdeb7ed910a3fa6dcb6363a8f90720d77491eabdc7923bc61e8f45  kbuild/arch/arm64/boot/dts/msm8996pro-anna_kr_rev-0-pmi8996.dtb
764ab75a290453a47aa9535b9be2df3a8902c22e7903f94150137f4ebbad0a28  kbuild/arch/arm64/boot/dts/msm8996pro-anna_kr_rev-1.0-pmi8996.dtb
15fd99f88757ad127fac4a0db112f11452aa9e1ece4bb1309ef9e74497a40d23  kbuild/arch/arm64/boot/dts/msm8996pro-anna_kr_rev-a-pmi8996.dtb
3df1416cd33f8c6187cbb324dd5ac7ceb0ddd0926ead175b04ef3c7086944286  kbuild/arch/arm64/boot/dts/msm8996pro-anna_kr_rev-b-pmi8996.dtb
```

Local output: ~/q8-w2-w3/w3-guarded-build. Detailed stock/gate reports remain local. Full offline unit discovery: 86/86 PASS (including 272032 oracle comparisons), previously 78/78. New SPMI/evidence negative tests reject changed offsets, SID, geometry, unsupported binding, changed MMIO and wrong stock hash. Existing CI workflow unchanged (credential lacks workflow-write scope); full Kbuild and new tests verified locally, not claimed as GitHub Actions results.

Reproduction (with pinned tools as above):

```sh
python3 tools/kernel/stock_otp_evidence.py <exact-X800L20a-boot.img>
python3 -m unittest discover -s tests
python3 tools/kernel/dtb_spmi_review.py <candidate-dtb-dir> <stock-dtb-dir> --stock-manifest kernel/anna/candidates/stock-comparison.json
python3 tools/kernel/dtb_power_gate.py <candidate-dtb-dir> <resolved.config>
```

The evidence extractor requires liblz4; the oracle test requires a host C compiler. Both hardware reviews exit nonzero while blocked.

| Scope | Verdict |
|---|---|
| W2 / guarded ANNA link | BUILD_VERIFIED |
| V1.8 stock table/log match, host decision core | STATIC_VERIFIED (host oracle PASS) |
| OTP hardware actuator | BLOCKED (not integrated) |
| GPIO address identity | STATIC_VERIFIED (8/8) |
| SPMI electrical/IRQ ownership and complete power policy | BLOCKED |
| Physical boot, charging, audio, thermal, suspend/resume | NOT_EXERCISED |
| Install/flash | BLOCKED |

W3 is still open. The guard prevents this incomplete main-charger driver from probing but must not be interpreted as a safe boot profile. No main merge, partition write or flash.

## W3 active main-charger continuation (2026-12-05)

This section supersedes the guarded continuation's blanket probe refusal and is the
current branch result. W2 genuine ANNA link remains BUILD_VERIFIED. W3 now
contains an actual main SMBCHG actuator and fuel-gauge integration, not merely
a decision header or refusal stub. The deliberately limited development profile
is **not** a stock-equivalent charging implementation and remains **BLOCKED for
installation**. No device interaction was performed.

### Implementation and source provenance

* 0009 adds CONFIG_LGE_ANNA_OTP, checked FG snapshots with per-instance locks,
  boottime freshness, generation invalidation on battery/profile/restart/suspend,
  and valid selected battery-profile voltage. Raw and compensated temperature
  are not invented; no fallback constant or cached last-good sensor reading is
  accepted as a newly valid sample. The existing native LG FG compensation is
  retained, but exact 20a compensation equivalence is not proven.
* The V1.8 state machine from 0007 now drives the native QPNP SMBCHG current and
  enable votables. One serialized controller uses hold, parallel hold, limits,
  release; failed transactions reassert hold and retry. Register readback
  checks main FCC, float-voltage and charge-enable state. Input source state
  and a negotiated PSY ICL vote are required. Thermal-level changes use the
  native QCOM ICL table, with stop/recovery handling. FG, SMBCHG and SMB1351
  objects compiled independently and again in full Kbuild.
* Explicit conservative main-only development choice: no independent
  parallel/HV policy is asserted. SMB1351 suspend writes and mode/command
  readback propagate real I2C failures; enable requests are refused in this
  profile. Main FCC budget derives from the 20a DT total (3100 mA) and main
  share (40%, 1240 mA before native discrete rounding). Native ICL max 2000
  mA and thermal table [1500,700,600,0] come from all eight stock DTBs; float
  ceiling is the lower of board 4400 mV and selected profile max voltage.
  These are source/DT provenance facts, not validated physical settings.
  V1.8 warm current and hysteresis are unchanged. HVDCP and non-low-voltage
  charge release are held; suspend/shutdown/remove request hold and resume
  requires fresh FG samples. Charging during deep suspend is intentionally
  not enabled. Failed I2C/PMIC commands are NOT proof that hardware is off.
  The old 0008 probe refusal stays as a fallback if CONFIG_LGE_ANNA_OTP is
  not selected; it is no longer the active path in this build.
* Removed foreign SoMC SMBCHG/FG extensions and LGE adjustable-limit
  dependency in the ANNA hardware fragment; no change to other boards'
  resolved profiles. 0010 removes inherited MTP PM8994 GPIO14 backlight
  binding on both DSI controllers and the secondary preferred-panel binding,
  restores the two missing stock Itech profile fields, and removes MTP
  auto float-voltage adjustment. All these changes are exact 20a DT
  observations across all eight tuples, not guessed electrical data.

### Validation and evidence

Two clean full ANNA builds succeeded: the actuator-only intermediate
4e06dcab75661774696b6e38e20f78ddc75bf44d, then the final actuator + DT
correction build below. 91/91 offline unittest cases PASS, including the
272032 historical V1.8 oracle comparisons and actual patched C host fault-order
test (hold/parallel/limit/release errors, rehold, invalid input, profile,
temperature, voltage and thermal-stop cases). Host callbacks are test fixtures,
not claimed to be simulated hardware. All eight HPLUS symbols and six
non-inlined real actuator/FG symbols are present in the final AArch64 ELF.
Image.gz integrity verified. Existing upstream Kconfig HDMI dependency
warning remains; no unsupported HDMI feature claim. The first test run
without Clang on PATH failed for pre-existing vendor tests; the pinned
toolchain rerun and final run passed. No installable boot/recovery package.

Exact build/source lock:

```
kernel_base=d06f8fdaba1f951e917c71965605dd3fd4dc8734
kernel_tree=75f2406fce608e7726feda9a982976c2f3d54565
kernel_commit=d134c8396ab45190d0378885ff85fb73230ca23d
```

Patch hashes:

```
7f194e4e40e1ae151bab85828988f95a6c739fb5161dd3e98c34611a3f5cdbaa  0009-anna-otp-main-actuator.patch
a3bae772986939fb7e1dfd728e6366dd8a9edd678a7807ec8810a864a28a2b25  0010-anna-stock-power-display-dt.patch
```

Final artifact SHA256 (relative to output):

```
f5ac308c84f1931eccfd0f33fd367b20bd49e3e82ebe1f339cced4165b5bdac8  resolved.config
299dc4b71a4497b09034531ec994c3ae59e0e733af39226829c4dd8d9bf53d76  kbuild/vmlinux
817327949f6eeaaedbc3e1f892fe0dbe5cfe01b470e16e843aa6142592d47be8  kbuild/arch/arm64/boot/Image.gz
267d011a8c679df8d1bdee134b0660ae92e872c8464aee3c4de49bf150a66988  kbuild/arch/arm64/boot/dts/msm8996-anna_kr_rev-0_v3-pmi8996.dtb
6456e2a071762cd8eec516f051f9cfdd60eeb7303bcc3ba8be85b938e862319d  kbuild/arch/arm64/boot/dts/msm8996-anna_kr_rev-1.0_v3-pmi8996.dtb
8a2dff83c6a7b0dc770ae09376c77684a69a38c46db9058681ebef0e809b68c3  kbuild/arch/arm64/boot/dts/msm8996-anna_kr_rev-a_v3-pmi8996.dtb
532158a7239fbdb2a499b60ee9d81700e0c6e06d62510ff06932bd4533ca7bfd  kbuild/arch/arm64/boot/dts/msm8996-anna_kr_rev-b_v3-pmi8996.dtb
ce0beabac88193a1aa1d669ef5ac84f7c4b1b494a6327924efc4ddbdaaaca5dc  kbuild/arch/arm64/boot/dts/msm8996pro-anna_kr_rev-0-pmi8996.dtb
356e04c429cd371b9fb34aeaa31029ab48c48c3e9ecd950f70c607db65b8e89b  kbuild/arch/arm64/boot/dts/msm8996pro-anna_kr_rev-1.0-pmi8996.dtb
4f9eabd33b698881810d57fc47ab057fc01aac53f0d60606ed593f9e95554b0f  kbuild/arch/arm64/boot/dts/msm8996pro-anna_kr_rev-a-pmi8996.dtb
f547b5508803aaac560f86380479ad896ca33bc40b18ba2edd2eaedeeb17c087  kbuild/arch/arm64/boot/dts/msm8996pro-anna_kr_rev-b-pmi8996.dtb
```

Final linked actuator symbols:

```
ffffff800892c8b0 t anna_charger_release
ffffff8008931158 t anna_charger_resume
ffffff800892c80c t anna_charger_set_limits
ffffff8008930f2c t anna_charger_suspend
ffffff800892bd8c t anna_charger_work
ffffff8008933038 T qpnp_fg_anna_sample
```

Full structured evidence (hashes, tuple-specific reviews, symbol lists,
test results): [W3-ACTIVE-EVIDENCE.json](W3-ACTIVE-EVIDENCE.json).
Local final build output: ~/q8-w2-w3/w3-complete-final; detailed build and
test logs remain local. No proprietary firmware content committed.
Build verified locally in WSL, not a GitHub Actions or hardware result.
The source lock is recreated by the deterministic patch application;
independent byte-identical rebuilds are not claimed.

### Eight-tuple static review

All 8 stock blobs paired by full SoC/board/PMIC tuple and pinned SHA256.
8/8 main-only required charger bindings, selected charger/FG limit
properties and peripheral register addresses match. Named charger/FG
IRQ SID/peripheral/bit identifiers match after the legacy 3-cell to
4-cell translation; this is **identity only**, not IRQ trigger/ownership
or delivery proof. All three battery profiles per tuple, the two stock
SW49407 panel definitions (command bytes and resolved config), DSI0
preferred panel, supply references, GPIO and pinctrl states, and touch
properties and resolved pinctrl references match in the reviewed scope.
DSI1 has no preferred panel or cell-index in either stock/candidate;
remaining inherited reset/TE GPIO and pinctrl differences are recorded,
not silently ignored. The native 4.4 charger has an added dpdm-supply
binding. Runtime DPDM/regulator sequence and SPMI summary IRQ flags,
reserved channel, arbiter revision and APID ownership remain unproven.
No audio gate override; raw ESS/GPIO provider-equivalence review still
BLOCKED. Do not infer safe electrical behavior from the address check.

### Final disposition and handoff

| Scope | Verdict |
|---|---|
| W2 full genuine ANNA kernel + 8 HPLUS symbols | BUILD_VERIFIED |
| V1.8 decision core + transaction ordering | STATIC_VERIFIED (host tests PASS) |
| Main-only checked FG / SMBCHG / SMB1351 hold actuator | BUILD_VERIFIED |
| Native power binding, selected register/IRQ identity, main panel/touch review | STATIC_VERIFIED (8/8, scoped) |
| Parallel/HV charging, charging in deep suspend | BLOCKED (intentionally held) |
| Stock full thermal engine and JEITA equivalence, PMIC/IRQ/regulator runtime | BLOCKED |
| Raw audio DT equivalence, boot feasibility and hardware functionality | BLOCKED / NOT_EXERCISED |
| Installation / flash authorization | BLOCKED |

This completes the build-level W2 and the implemented main-only W3
development slice. It does not close full W3 hardware safety, nor does
the conservative profile satisfy all normal charging-use cases. To
enable those paths, review the exact stock thermal policy (20a
thermal-engine-8996.conf is non-plaintext; 20j unavailable), parallel
current/float programming and safe sequencing, suspend/wakeup contract,
FG compensation, regulator/IRQ/APID behavior, and runtime fault recovery.
An independent source review is still needed, followed only by separately
authorized physical testing with a verified recovery plan. No main merge,
phone operation, partition write or flash performed.

Reproduce from the pinned toolchains using the existing anna build wrapper,
then run tools/kernel/dtb_power_gate.py, tools/kernel/dtb_spmi_review.py and
tools/kernel/dtb_power_display_review.py on the exact compiled DTBs and
private hash-pinned 20a stock DTB set. The last two reviews intentionally
exit 1 for remaining installation blockers. Unit tests:
`python3 -m unittest discover -s tests` with pinned Clang on PATH.
