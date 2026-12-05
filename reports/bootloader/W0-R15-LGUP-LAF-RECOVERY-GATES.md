# W0-R15 — Exact ANNA: stock LGUP, LAF and rollback gates

Date: 2026-12-05 KST. Parent W0 HEAD: `d38fb06ae5d63ba12b20455e71f0fba7976a5a57`; integration reference: `d230a48c569d28e6715d0af0188471b55a0ba300`. This is a follow-up to W0-FEASIBILITY and the USB probes, not an authorization to flash or a revision of the historical observations.

## Verdict

- R1-B01 custom boot/recovery: **BLOCKED**. No authorized ANNA bootloader unlock, unsigned recovery acceptance or independent hard-brick rescue is demonstrated.
- Exact X800L20j acquisition and offline integrity: **STATIC_VERIFIED**. Prior absence of 20j is superseded.
- Exact device download mode, LGUP model communication, model DLL loading and KDZ selection: **VERIFIED_ON_DEVICE**. Prior inability to enter download mode is superseded.
- Recovery-only restore and direct unauthenticated partition access: **BLOCKED**.
- Stock full restore, downgrade, on-device anti-rollback fuse state, custom recovery boot: **NOT_EXERCISED**.

## Firmware evidence (PC only)

| KDZ | Bytes | SHA-256 | DZ ARB | All chunks |
| --- | ---: | --- | ---: | --- |
| X800L10h_00_0202.kdz | 2959232147 | d395e95028df9dd01216e7b64544a6b86fd7edb0d38e4a6a2204801911e0a4b1 | 0 | 103/103 |
| X800L20a_00_0828.kdz | 2676428393 | ccbc51bd8a3db3b7b2b0df2f0dc212255417e976b09c1c29cdaba80c3075314d | 0 | 106/106 |
| X800L20j_00_0426.kdz | 2707909991 | 473973f64a2c0acacacd89df7edc67ff1cebb80b71b7ffa054e92b3f32d11a69 | 0 | 101/101 |

All three exact local KDZ hashes matched previously recorded SHA-256; model LGM-X800L, DZ headers CRC and chunk-header MD5 validated. Newly implemented streaming verifier decompressed all 310 chunks; length, MD5, CRC32 and full compressed DZ data MD5 matched. Per-version decompressed payload counts are 5,812,363,264 / 4,837,412,864 / 4,901,031,936 bytes. These are integrity checks, not proof of OEM signature acceptance.

20a and 20j partition-name sets and tested boot-critical DZ allocation tuples (LUN/start/count) match, including recovery (4/10246/10368), recoverybak (4/20614/10368), aboot (4/32006/512), laf (0/6/24576) and xbl (1/6/768). Full chunk layout is not identical. Prior device geometry matched both recovery partition capacities (42,467,328 bytes). The 20j stock recovery payload (25,059,328 bytes, SHA-256 6ee03eb51a840f5eaa09e54a2b9fe9a8d1b694c47bc1672fead1db22e80b29ad) matches recoverybak in KDZ; the zero-padded modeled image is not proof of current partition contents.

The executable ELF load segments of 20a and 20j aboot match; XBL, TZ, HYP, RPM, devcfg, keymaster and common libraries differ. PMIC load segments match. Observed leaf-certificate OU fields match for the compared Qualcomm ELF components, including SW_ID and HW_ID. This is metadata comparison, not validation against hardware trust roots, fused rollback counters, or actual downgrade authorization. Same DZ ARB does not guarantee safe downgrade.

## Device evidence

- Exact LGM-X800L / anna_lgu_kr, current X800L20j; prior Android query locked=1, verified boot green.
- USB-A to C PC-direct connection. ADB reboot download produced a short-lived 1004:633A enumeration, followed by normal Android. Physical download-mode entry subsequently held 1004:633A.
- LG Mobile Driver 4.8.0.0 installed by user; MI_00 modem, MI_02 serial COM6, composite all healthy.
- LGUP Lab 1.16.0.3 using exact KDZ-extracted model DLL 1.0.36.0. DLL SHA-256 b41ca67d16f6c8a297d44ad544ea1d969662221ae7479f16f8302cf8e75b9924; 20a DLL byte-identical. Administrator-approved PC-only copy to LGUP common model directory resolved loading failure. LGUP model handshake received LGM-X800L and GUI displayed X800L20j, COM6, STANDBY.
- Exact X800L20j KDZ selected under UPGRADE, independently observed in GUI. No Start action, no flash, no factory reset. Filename selection is not a successful device preflight or write.
- Only REFURBISH / UPGRADE / FOTA Upgrade exposed. PARTITION DL/DUMP strings and code references exist in original DLL, but UI availability, authorized execution and recovery-only restore not demonstrated. No patched DLL or unrelated device loader was installed.
- Direct bounded LAF HELO over verified COM6: response HELO, protocol 0x01000009, minimum 0x01000008, valid CRC and inverted-command trailer. A first subsequent probe stopped at CRC mismatch (host validation issue/uncertainty); corrected host request reproduced valid HELO and then OPEN of /dev/block/bootdevice/by-name/recovery returned FAIL 0x8000010A (ACCESS_DENIED), valid CRC and trailer. No READ or CLSE after denial; no authentication attempt, write, erase, command execution or reboot. This establishes transport and unauthenticated access denial, not absence of all authorized LAF paths.

## Boot and rollback disposition

Prior exact-20j static reports found no ordinary fastboot boot command registration (getvar/download only), no supported LAF RAM Android-image boot route in inspected command table, and no device-compatible EDL programmer in the KDZ. The existing TWRP candidate (25,128,960 bytes; SHA-256 1d0a45f2b461e5eddc2a0b914ac114b1724ef05412d2b29a63fe4b49f417b7d1) uses stock recovery kernel/DTB but lacks LG stock signature. Actual image acceptance is not tested. The V20 precedent is not ANNA authorization. 20a aboot load-code equality defeats the inference that 20a alone exposes ordinary fastboot boot.

Conditional next gate: back up user data and explicitly authorize **same-version X800L20j stock UPGRADE only**, on exact model, with stable USB and adequate charge. UPGRADE may fail or wipe; successful same-version flash plus Android boot, model/build, storage/charging/audio checks and reproducible download-mode re-entry would validate a conditional stock recovery route, not recovery from broken LAF/XBL. Do not infer that it authorizes downgrade, REFURBISH, partition writes, unlock or TWRP. Device-specific NV/user partitions are not backed up by KDZ; independent EDL/service rescue still unverified. Further downgrade requires separate risk approval and a justified test objective. No device writes or TWRP boot were performed in this follow-up.

## Local reproducibility and provenance

Local (not committed) PC evidence root: %LOCALAPPDATA%/Q8-Resurrection/firmware/X800L20j-offline/bootloader-inspection/rollback-r2/. Scripts and output: compare_kdz_rollback.py, kdz-rollback-comparison.json, verify_all_dz_chunks.py, full-kdz-integrity.json, inspect_lgup_modes.py, lgup-static-modes.txt, lgup-mode-references.txt, laf-helo-readonly.json, laf-recovery-read-probe-r2.json. Full proprietary payloads, device identifiers, raw logs and screenshots are not published. DZ structure compared against locally retained KDZTool source; protocol framing and error interpretation checked against https://github.com/Lekensteyn/lglaf/blob/master/protocol.md and https://github.com/Lekensteyn/lglaf/blob/master/lglaf.py. This is a report-only change; no main merge or ROM build claim.
