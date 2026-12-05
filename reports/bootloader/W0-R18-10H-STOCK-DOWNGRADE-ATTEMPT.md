# W0-R18 — X800L20j → X800L10h stock UPGRADE attempt

2026-12-05 KST. Target LGM-X800L / anna. Previous W0 head 79ad2e1f31535c7f5b8a5e9a3a1e69db466abf33. User explicitly approved the stock downgrade after discussion of data loss and possible loss of boot/download-mode recovery.

## Executed
- Existing verified LGUP Lab 1.16.0.3 and exact 20j-derived common DLL 1.0.36.0 retained. No modified DLL or mixed-model loader used.
- Preflight: COM6, LGM-X800L / X800L20j, STANDBY, UPGRADE selected (not REFURBISH), exact X800L10h_00_0202.kdz selected. Both KDZ and DLL SHA-256 verified against prior evidence. Backup of user data and device-specific calibration, live rollback fuses and recovery from early boot-chain damage remained unverified.
- 11:29:59: Start invoked exactly once. UI invocation returned success; LGUP log reports worker start.
- 11:30:35–11:31:53: LGUP responsive, COM6 and composite/modem interfaces present without driver errors.
- 11:32:14: COM6 disappeared from LGUP port scan.
- 11:34:39: no matching LG Android/download-mode USB, Qualcomm 9008, unknown USB device or Q8 ADB connection detected. LGUP completion/error screen not observed; screenshot-monitor elevation was canceled. No automatic repeat, abort, reset, cable disconnect, additional flash, or TWRP action.

## Status
Downgrade completion and X800L10h boot: BLOCKED (outcome unconfirmed, not a demonstrated failed flash or hard brick). Post-downgrade download-mode reentry: NOT_EXERCISED. Need actual LGUP completion/error display and device screen state before any recovery action. No inference of successful writes to any particular partition from the worker start and COM detach alone.

Local evidence: firmware/X800L20j-offline/bootloader-inspection/rollback-r2/downgrade-10h-20261205-112858/ (preflight, start-request.json, start-transcript.txt, latest-verification.json). No proprietary files or identifiers uploaded.
