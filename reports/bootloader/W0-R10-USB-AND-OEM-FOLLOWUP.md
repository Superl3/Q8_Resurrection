# W0-R10 — Post-R9 USB and OEM menu follow-up

Parent 0fb477bc387f292249a681edb4081adb4e011566, PR #12. User reported that the OEM setting disappeared after R9 and requested further attempts. No device command succeeded because Q8 was not enumerated; no mode transition, setting change, reset, unlock, flash or driver change was performed.

Fresh Windows present-device and ADB/Fastboot enumeration: zero LG USB devices, zero Q8 ADB descriptors, zero Fastboot devices. Repeated checks concur. User's OEM menu observation is reported, not independently verified. R8 verified permission ON and R9 preflight also confirmed permission=1, lock=1, green; post-R9 state is unknown.

Read-only historical PnP records include Q8 WPD PID 633E, 61F9 composite/WPD/ADB, 631D composite/WPD/ADB, and LGM-X800L PID 631F. All these historical records are currently non-present (Unknown status). PID 631F record:
- USB VID_1004 PID_631F, REV_0318; compatible interface FF/42/01 (ADB).
- Windows driver description ADB Device, Microsoft WINUSB 10.0.26100.9549.
- Last arrival 2026-12-04T19:54:48.086Z, removal 2026-12-04T19:54:57.667Z. Kernel-PnP configuration events 400/410 at approximately arrival. This was before R9's 20:01:58Z mode request. Not evidence of Fastboot or LAF enumeration.
- No matching System log events in queried three-hour window; UserPnp DeviceInstall log unavailable. Filtered queries are not a full USB bus trace. No serials published.

AOSP Settings reference source (not LG's exact implementation) shows OEM preference visibility can depend on persistent-data-block configuration, and enablement is separately controlled. Menu disappearance alone cannot establish unlocked state or permission loss. Recheck exact model, lock/verified boot, OEM permission and visible UI after normal ADB recovery. No attempt to change protected settings or persistent-data contents.

Next physical test proposed: non-writing normal LG Download Mode enumeration via power off, volume up held while connecting data USB, as described on the exact X800L firmware catalog. Stop if unexpected recovery/reset prompt; no LGUP Start, flash, downgrade or partition operation. This mode is distinct from Fastboot and may help distinguish Android USB gadget trouble from absence of service transport. It is not an unlock path by itself. R6 signed LGUP DLLs remain local; application compatibility and stock recovery not established. Exact display/return after R9 remains unverified. R1-B01 and installation authorization remain BLOCKED. Do not repeat identical standard Fastboot reboot absent material new evidence.

References:
- https://android.googlesource.com/platform/packages/apps/Settings/+/1ad58d0/src/com/android/settings/DevelopmentSettings.java
- https://source.android.com/docs/core/architecture/bootloader/locking_unlocking
- https://lg-firmwares.com/downloads-file/16706/X800L20a_00_0828 (third-party exact-model catalog instructions; not actual device verification)
