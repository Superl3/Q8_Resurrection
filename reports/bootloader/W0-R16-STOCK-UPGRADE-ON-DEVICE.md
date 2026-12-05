# W0-R16 — Exact X800L20j stock upgrade on device

Date: 2026-12-05 KST. Target: LGM-X800L / anna / anna_lgu_kr. Prior W0 head: 8824dbff9f99680eb815519cc937dacafff13258. User explicitly approved the same-version stock UPGRADE operation; no authorization for downgrade, bootloader modification, or TWRP flashing was inferred.

## Inputs and observations

- KDZ: X800L20j_00_0426.kdz, 2,707,909,991 bytes, SHA-256 `473973f64a2c0acacacd89df7edc67ff1cebb80b71b7ffa054e92b3f32d11a69`, rehashed immediately before the operation.
- LGUP Lab 1.16.0.3; exact KDZ-derived LGUP common DLL 1.0.36.0, SHA-256 `b41ca67d16f6c8a297d44ad544ea1d969662221ae7479f16f8302cf8e75b9924`, rehashed before operation. LG Mobile Driver 4.8.0.0.
- Preflight: download mode USB 1004:633A, COM6, no driver errors, exact model and installed X800L20j in LGUP, UPGRADE selected, exact KDZ selected, STANDBY.
- 11:15:52 KST: Start invoked once; success return from UI invocation and LGUP log reports worker started. Screen captures showed 22%, 30%, 37%, 43%, 53%, 58% at system step. Later non-elevated captures failed due to foreground/privilege restrictions; no abort or duplicate Start.
- 11:17:51: COM6 disappeared; subsequent elevated read-only capture at approximately 11:19 showed **100%, COMPLETE!, 02:40**. The complete set of actually written partitions is not established by the available log; do not infer every boot-chain partition was rewritten.
- 11:19:50: ADB returned on exact anna target; X800L20j, Android 8.0.0, sys.boot_completed=1, ro.boot.flash.locked=1, verifiedbootstate=green. User independently reported normal appearance and ADB after USB reconnection.
- 11:20:16: read-only postboot check confirms enforcing verity, audioserver and zygote running, AudioFlinger hardware status 0, Wi-Fi enabled, Bluetooth off, display/input/thermal/battery services registered, USB powered, battery 100%, temperature 40.0 C. These are service-level observations, not functional DAC, touch, Wi-Fi throughput, or suspend/resume tests.

## Disposition

- Same-version X800L20j LGUP UPGRADE + stock Android boot + ADB: VERIFIED_ON_DEVICE.
- This demonstrates a usable stock reinstall path when the existing download mode and storage remain functional. Recovery-only selection, recovery partition readback, repair of an actually damaged recovery, and recovery from damaged LAF/XBL/other early boot chain are NOT_EXERCISED or BLOCKED. Do not advertise universal unbrick or unconditional rollback.
- Download-mode reentry after this upgrade: NOT_EXERCISED.
- 20a/10h downgrade: NOT_EXERCISED. Package ARB 0 and matching compared certificate fields are static evidence, not live fuse authorization.
- Custom recovery/boot acceptance: BLOCKED; locked/green after successful stock upgrade. TWRP was neither flashed nor booted. R1-B01 remains open.
- No other write operation, downgrade, or bootloader modification was performed. No proprietary binary, personal device identifier, or raw logs are published.

Local evidence: firmware/X800L20j-offline/bootloader-inspection/rollback-r2/same-version-upgrade-20261205-111549/ (start-request.json, redacted progress and completion screenshots, post-upgrade-adb-verification.json). Preserve original evidence locally; do not redistribute KDZ or DLL.

Next decision: confirm post-upgrade download-mode reentry; allow device to cool and establish user data backup and explicit approval before any separate downgrade. No same-version success alone authorizes or proves safety of older early boot firmware. Keep exact custom boot feasibility separate from recovery transport availability.
