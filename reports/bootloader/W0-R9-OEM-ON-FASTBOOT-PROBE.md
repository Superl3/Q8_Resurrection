# W0-R9 — OEM permission ON, standard boot interface observation

2026-12-05 KST. Parent e5113bbd91c79f071ae8316bea60eabde5b48cf4, PR #12. User explicitly approved a non-destructive second standard Fastboot mode probe with OEM permission ON. One targeted standard reboot was issued. No unlock, reset, flash, erase, permission change, or cross-model operation.

## Verified observations

Fresh preflight: exactly one matching LGM-X800L / anna / X800L20j; sys.boot_completed=1, ro.boot.flash.locked=1, verifiedbootstate=green, veritymode=enforcing, sys.oem_unlock_allowed=1, sys.usb.state=charge_only,adb, battery 100%. No preexisting Fastboot device. Host PnP enumerated LG VID_1004&PID_61F9 composite and MI_00 WPD / MI_01 ADB, all OK. State rechecked before reboot.

| UTC | Event | Result |
|---|---|---|
| 2026-12-04T20:01:54.523645Z | preflight | passed |
| 2026-12-04T20:01:55.468752Z | host USB | LG composite, WPD, ADB OK |
| 2026-12-04T20:01:58.021293Z | standard reboot request | exit 0 |
| 2026-12-04T20:01:58.072488Z | transport | ADB absent, Fastboot count 0 |
| 2026-12-04T20:02:38.408099Z | observation ended | 40.4 s, ADB absent seen, Android online false, no Fastboot observed |
| 2026-12-04T20:02:39.255968Z | host PnP | filtered relevant USB list empty |

Python probe exit 11 (NO_FASTBOOT_OBSERVED); the wrapping PowerShell exited 0 after printing the probe exit code. No getvar, get_unlock_ability or fastboot reboot command was reached. Subsequent independent host check: Q8 ADB descriptor count 0, fastboot count 0, LG VID USB count 0.

Local helper and sanitized JSONL evidence: %LOCALAPPDATA%/Q8-Resurrection/w0-r7-device-check/r9_standard_fastboot_probe.py and r9-fastboot-20261204T200154*.jsonl (timestamped filename; inspect exact local filename). No serial or full PnP IDs retained in report.

## Comparison and gate

R7 OEM OFF and R9 OEM ON both yielded successful standard reboot request, no observed Fastboot, and loss of USB/ADB enumeration. The R7 device later returned to ordinary Android with USB reconnection; R9 physical display and Android return remain unconfirmed as of this report. This establishes lack of observed standard Fastboot in two bounded experiments, not that all Fastboot interfaces are absent or that the phone is bricked. OEM permission alone did not resolve the observed transport issue. Do not repeat the same mode request.

First restore and verify normal Android/USB under physical supervision. No further mode transition until exact device state and normal return are confirmed. Prior R6 signed LGUP auxiliary library provenance is independent of actual rescue compatibility; current 20j restore coverage remains unproven. R1-B01 and install authorization remain BLOCKED. No actual unlock, recovery installation or PR merge. No further web search or external inquiry in this pass.
