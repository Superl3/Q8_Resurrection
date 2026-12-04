# W0-R12 — Standard LG Download Mode request and host enumeration

2026-12-05 KST. Parent a33b239f528269faf0c76003bc3bed5ea8156730, PR #12.

User authorized continuation after restoring ADB. R11's Fastboot experiment was not repeated. One targeted ADB request for LG Download Mode was issued. No unlock, flash, reset, erase, partition reads/writes, driver change, forced service mode or cross-model operation.

## Normal Android recovery

After R11, Windows recognized VID_1004 PID_61F9 composite, WPD MI_00 and ADB MI_01, all OK. The Q8-matched ADB transport was initially offline. A single serial-targeted host reconnect returned success but remained offline; other devices/server untouched. The user subsequently restored ADB. Fresh exact-model checks: LGM-X800L, anna, X800L20j, boot complete 1, flash.locked=1, verified boot green, OEM permission 1, USB state charge_only,adb, battery 100%. Normal Android return after R11 verified.

## Download Mode observation

New local probe r12_download_watch.py (68 lines) recorded a single standard ADB reboot request for download mode, alongside concurrent passive PnP enumeration. Exact model, build, locked/green state and battery gates checked before request.

| UTC | Observation |
|---|---|
| 2026-12-04T20:29:21.838870Z | preflight passed |
| 2026-12-04T20:29:22.702478Z | LG composite/WPD/ADB present and OK |
| 2026-12-04T20:29:25.729373Z | download reboot request exit 0 |
| 2026-12-04T20:29:25.769066Z | ADB absent |
| 2026-12-04T20:29:27.025704Z | filtered USB list empty |
| 2026-12-04T20:30:01.494893Z | observation ended, Android not online |
| 2026-12-04T20:30:02.432465Z | USB monitor ended, 28 samples |

Observation duration about 35.8 seconds after request; total probe runtime 41.46 seconds. Sanitized JSONL SHA256 1f2bc41eb84555c9b835f66c571f824ec480d4353235abf8db587062b85926ab. Probe exit 0 means observation completed, not successful Download Mode entry. A transient MCP initialization conflict occurred while polling, then output retrieval recovered; no repeat command. Independent final host check: zero related USB entries, zero Q8 ADB descriptors, zero Fastboot entries.

Local-only helper and JSONL under %LOCALAPPDATA%/Q8-Resurrection/w0-r7-device-check/. No serial or personal log published.

## Assessment

VERIFIED_ON_DEVICE for return to normal Android before R12 and unchanged firmware/lock/OEM permission. Download Mode transport NOT_OBSERVED on current host; actual physical screen/mode and subsequent Android return unconfirmed. Neither command success nor enumeration loss proves Download Mode entry, lack of service support, or a brick. LGUP recognition and restore not exercised. R1-B01 remains BLOCKED. Do not repeat the same mode request without materially new evidence. First inspect physical display and restore normal Android/USB. A known-good alternate data cable/host/port and exact device screen observation can help distinguish connection failure from mode support. No PR merge or installation authorization.
