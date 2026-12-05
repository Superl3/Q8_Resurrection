# W0-R17 — Post-upgrade download-mode reentry and downgrade GPT preflight

2026-12-05 KST. Target LGM-X800L / anna. Previous W0 head eec86d0566a151df68fc38aabcb126d503eeb1b2. No new flashing, downgrade, bootloader modification, reset or TWRP boot authorized or performed.

## Exact post-restore reentry
- After successful R16 same-version stock upgrade and Android/ADB return, user entered physical download mode again.
- 11:23:34: Windows USB 1004:633A, LGE AndroidNet USB Modem, composite and serial COM6 all OK/CM_PROB_NONE.
- 11:24:59: direct read-only LAF HELO on exact COM6 interface returned HELO, arg1 0x01000009, arg2 0x01000008, zero body, valid CRC and inverted-command trailer. No storage commands sent.
- Post-upgrade download mode and LAF transport: VERIFIED_ON_DEVICE.
- Existing LGUP still displayed previous completed session title. Normal CloseMainWindow requested only after checking previous completion and a single start event; process remained present. Fresh LGUP model interrogation is NOT_EXERCISED. No second Start invocation.

## Offline GPT verification
All three original KDZ SHA-256 values rechecked. Parsed all PrimaryGPT/BackupGPT chunks directly from each original KDZ, verified decompression length, chunk MD5/CRC, GPT header CRC, entry-array CRC, primary/backup reciprocal header LBAs, disk identity and entry-byte equality within each KDZ and LUN. All 7 LUNs per release passed (42 GPT copies total). All 68 partition rows match across releases in label, LUN, start/end, capacity, type GUID and attributes. Cross-release unique GUID equality was not tested or required. Results STATIC_VERIFIED.
- X800L10h: d395e95028df9dd01216e7b64544a6b86fd7edb0d38e4a6a2204801911e0a4b1
- X800L20a: ccbc51bd8a3db3b7b2b0df2f0dc212255417e976b09c1c29cdaba80c3075314d
- X800L20j: 473973f64a2c0acacacd89df7edc67ff1cebb80b71b7ffa054e92b3f32d11a69
- All DZ package ARB = 0 (R15); hardware fuses unknown.
- All three packages contain same 39 named payload categories (GPT categories repeated per LUN). Persist and modem chunk MD5/length sequences differ in both older packages vs 20j. Factory and rct sequences match. Actual LGUP selected-write behavior and device-specific calibration preservation not established.
- 10h aboot, XBL, TZ, HYP, RPM, devcfg, keymaster, cmnlib/cmnlib64 load-segment changes vs 20j. PMIC load segments match. Comparison of ELF segments is not applicable to Android boot-format LAF/recovery images; no equality claim for their execution code from this test. Compared certificate OU fields match for tested ELF components, not proof of hardware trust or fuse authorization.
- 10h package LGUP DLL file version 1.0.31.0; 20a/20j DLL 1.0.36.0 and identical. Do not replace current working model DLL or mix firmware components without independent compatibility validation.

## Gates
- Same-version upgrade, normal boot, ADB and download-mode reentry: VERIFIED_ON_DEVICE.
- 10h/20a downgrade: NOT_EXERCISED, no separate approval. 10h has greater research relevance than 20a because 20a aboot executable segments are unchanged vs 20j.
- User data backup and preservation of device-specific calibration/security state not established. No raw partition backup claimed. Prior nonauthenticated recovery OPEN refused.
- Actual downgrade acceptance, post-downgrade download-mode availability, recovery from damaged LAF/XBL, custom recovery acceptance remain unverified/blocked. Same-version success and package ARB/GPT equivalence do not guarantee cross-version safety.
- Before separate downgrade: obtain explicit user approval covering potential data loss and loss of normal download mode, establish backup, check battery temperature/charge after normal boot, re-establish fresh LGUP identification and verify exact target KDZ, no unrelated writes.

Local evidence: firmware/X800L20j-offline/bootloader-inspection/rollback-r2/gpt-downgrade-preflight.json, verify_gpt_downgrade.py, post-upgrade-laf-reentry.json. No proprietary firmware, device identifiers or raw logs uploaded.
