# W0-R11 — Restored USB transport and monitored Fastboot transition

2026-12-05 KST. Parent 02ba3ec92f4af87d84ac719a5ae10e33fbd02405, PR #12.

The user raised a possible USB connection fault and requested a fresh non-destructive verification, then authorized continuation after the ADB authorization prompt. A new normal-Android baseline and a single standard bootloader-mode request were exercised. No unlock, reset, flash, erase, permission change, forced service mode, driver change, cross-model operation, or partition access.

## New verified normal-Android baseline

Before authorization, Windows enumerated LG VID_1004 PID_61F9 composite, WPD MI_00 and ADB MI_01, all OK. The unauthorized ADB serial matched the LG USB device internally; no identifiers published. After authorization, exactly one matching LGM-X800L was identified, separate from another ADB device.

- Model LGM-X800L / anna / X800L20j, boot completed 1, battery 100%.
- ro.boot.flash.locked=1, verifiedbootstate=green, veritymode=enforcing.
- ro.oem_unlock_supported=1, sys.oem_unlock_allowed=1.
- sys.usb.config, sys.usb.state and persist.sys.usb.config=charge_only,adb.
- Twenty consecutive exact-target read-only ADB uptime probes: 20 successful, 0 failed, 11.51 seconds total, individual elapsed times 85–119 ms.
- USB service reported mCurrentFunctionsApplied=true, mConnected=true, mConfigured=true, mUsbCharging=true, mUsbDataUnlocked=false. This is ADB connectivity, not proof of successful MTP transfer.
- Actual Developer options UI reopened and unique OEM preference read as present, enabled and checked=true; temporary UI capture removed. No setting toggle.
- Stability log SHA256 5873851a8777ea90beabd0fb29cff1f0aca0a9ebb39c2b81057dd2b9af3d8bdf. Short test cannot rule out intermittent physical USB faults.

## Single renewed standard Fastboot experiment

Additional material evidence for the retry: freshly restored ADB authentication, measured normal-Android USB stability, OEM permission ON, and concurrent host USB enumeration monitoring rather than only before/after samples. Exact device/build/lock/permission and battery gates passed; no preexisting Fastboot devices.

| UTC | Observation |
|---|---|
| 2026-12-04T20:22:59.335089Z | Preflight passed |
| 2026-12-04T20:23:00.229250Z | Host USB: VID_1004 PID_61F9 composite, WPD, ADB |
| 2026-12-04T20:23:03.309400Z | Standard reboot request exit 0 |
| 2026-12-04T20:23:03.362671Z | ADB absent, Fastboot count 0 |
| 2026-12-04T20:23:04.391505Z | Related USB list empty |
| 2026-12-04T20:23:48.582440Z | No Fastboot observed, Android offline |
| 2026-12-04T20:23:48.582787Z | USB monitor completed 36 samples |

Probe elapsed 49.9 seconds overall, approximately 45.3 seconds following reboot request. Probe exit 11 (NO_FASTBOOT_OBSERVED), wrapper exit 0. Log SHA256 86fec4a0a125ed4421402e1669c38aadeeaebc7c6dcca19815b79e218889d3ec. One transient MCP initialization error occurred while polling the process; output retrieval recovered and completed. No device action repeated.

Independent final host check: zero Q8 ADB descriptors, zero Fastboot devices, zero related present USB devices. No read-only Fastboot query or normal return command was reachable.

Local-only scripts/evidence: %LOCALAPPDATA%/Q8-Resurrection/w0-r7-device-check/r11_usb_stability.py, r11_fastboot_watch.py, r11-stability-*.jsonl and r11-fastboot-*.jsonl. No serials or full personal logs published.

## Decision and blockers

Normal Android and the OEM permission UI were independently verified before reboot. OEM permission remains distinct from actual bootloader unlock. R7 OFF, R9 ON and R11 ON with a freshly tested normal USB link all produced no observed Fastboot. This does not prove Fastboot is absent, a specific USB hardware fault exists, or the handset is bricked. The current physical screen/Android return is unconfirmed; transient interfaces shorter than the polling interval cannot be excluded.

Do not repeat the same standard reboot request without materially new evidence. Restore ordinary Android and USB under physical supervision first. ADB-triggered standard LG Download Mode and exact-model LGUP identification remain NOT_EXERCISED in R11 because transport is absent. Earlier user-reported physical Download Mode failure is not independent host verification. Exact-build stock restore coverage, early rescue, actual unlock and installation authorization remain BLOCKED. No PR merge or scope change.
