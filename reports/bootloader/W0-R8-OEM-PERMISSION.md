# W0-R8 — OEM unlock permission verification

2026-12-05 KST. Parent 8ff4cc2289ccd0ad5e211904bd8e991074b11362, PR #12.

User explicitly approved changing the ordinary Developer options OEM unlock permission only and checking device state. Prior R7 follow-up observed sys.oem_unlock_allowed=0 and actual UI switch unchecked. Fresh exact-model ADB gate and UI read on R8 found the setting already enabled. Who changed it and when are not established. No tap, permission toggle, reboot or destructive command was issued in R8. The local helper intentionally exited early (exit 1 from SystemExit with the string ALREADY_ENABLED; no touch sent), not an unlock failure.

| Observation | R7 follow-up | R8 fresh live |
|---|---|---|
| Model | LGM-X800L | LGM-X800L |
| Device | anna | anna |
| Firmware | X800L20j | X800L20j |
| sys.boot_completed | 1 | 1 |
| ro.oem_unlock_supported | 1 | 1 |
| sys.oem_unlock_allowed | 0 | 1 |
| Actual OEM preference switch | enabled, unchecked | enabled, checked |
| ro.boot.flash.locked | 1 | 1 |
| ro.boot.verifiedbootstate | green | green |
| ro.boot.veritymode | enforcing | enforcing |

The helper opened the ordinary Developer options activity and inspected the unique OEM row and its checkable switch using UTF-8 UI XML, then removed its temporary file. No unrelated UI text, serial or personal data is published. Local helper: %LOCALAPPDATA%/Q8-Resurrection/w0-r7-device-check/oem_permission_stage1.py.

VERIFIED_ON_DEVICE: OEM permission now ON according to property and UI; ordinary stock Android boot, lock and verified-boot properties intact. No claim of actual unlocked bootloader or supported fastboot interface. Prior R7 fastboot probe was conducted while permission was OFF; no second probe conducted in this pass. R1-B01 remains BLOCKED, as do independent exact-build recovery and custom image authorization. No actual unlock, factory reset, flashing, mode transition or installation; no change to recovery/safety gates or PR merge. A subsequent non-destructive standard interface check would be a separate operation, with the prior USB enumeration loss considered and user present for physical recovery.
