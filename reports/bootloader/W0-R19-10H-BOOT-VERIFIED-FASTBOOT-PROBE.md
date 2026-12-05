# W0-R19 — Successful X800L10h downgrade and bootloader-mode probe

2026-12-05 KST. Target LGM-X800L / anna / anna_lgu_kr. Prior W0 head 5b0f62c17dbb7a946d1750ce8d836293ce3bba36. Supersedes R18's unconfirmed boot outcome, not its observations.

## Actual downgrade result
- User reported Android booted and requested initialization, then completed initialization/setup and enabled developer debugging.
- 11:39:27–11:39:51: exact target authenticated ADB, stock fingerprint lge/anna_lgu_kr/anna:7.0/NRD90U/1803317351e92:user/release-keys, X800L10h, Android 7.0, patch 2018-02-01, sys.boot_completed=1.
- flash.locked=1, verifiedbootstate=green, veritymode=enforcing, block encryption. AudioFlinger hardware status 0; no functional DAC test. Battery 100%, 38.0–38.7 C.
- Stock X800L20j → X800L10h UPGRADE plus user initialization and successful boot/ADB: VERIFIED_ON_DEVICE. LGUP final completion screen itself was not observed, and preservation of previous userdata is not claimed.
- ro.oem_unlock_supported=1, sys.oem_unlock_allowed=1; global oem_unlock_allowed setting query returned null. Actual bootloader remains locked. Hardware antirollback property values not exposed through tested getprop keys.

## Read-only bootloader mode transition
- 11:40:17: exact target on Android USB 1004:631D, no preexisting fastboot target; adb reboot bootloader issued once, exit 0.
- 11:40:23–11:41:22: 12 poll samples over ~65 seconds; no matching Q8 USB, fastboot or Q8 ADB enumeration. No unlock, flashing, erase or other storage command. Physical display state not observed by tool.
- Fastboot reachability: BLOCKED in tested USB/mode transition. Does not establish permanent absence of fastboot or a hard brick. Post-downgrade download mode and ability to reinstall 20j from 10h still NOT_EXERCISED; no further device transition performed after lost USB.

## Next gate
Establish current physical device state and Android USB return or physical download-mode reentry before further work. Exact ANNA custom boot acceptance remains blocked. No new firmware write by this R19 check; the previously approved R18 stock downgrade did write firmware, and the user performed initialization. No proprietary binaries or device identifiers published.

Local evidence: firmware/X800L20j-offline/bootloader-inspection/rollback-r2/downgrade-10h-20261205-112858/post-downgrade-adb-verification.json and 10h-fastboot-probe.jsonl.
