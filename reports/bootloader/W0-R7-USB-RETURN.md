# W0-R7 follow-up — Android return and OEM settings UI

Parent d49aa462f0b63c2196ae2a1245038dfc086827c0. The user reported ordinary Android boot, initially charging only without USB enumeration, then restored the connection. Fresh targeted ADB and host PnP checks succeeded.

- Windows LG VID 1004 PID 61F9 composite device, WPD MI_00 and ADB MI_01 all OK.
- Exactly one matching LGM-X800L / anna / X800L20j, sys.boot_completed=1, ordinary shell UID 2000.
- Verified Boot green, flash.locked=1, verity enforcing; firmware unchanged.
- ro.oem_unlock_supported=1, sys.oem_unlock_allowed=0; developer settings and ADB enabled.
- sys.usb.config and sys.usb.state both charge_only,adb. ADB works; actual MTP file transfer not exercised.
- oem_lock and persistent_data_block services found.
- Resolved and opened the standard Android Developer options activity. Read-only UI hierarchy inspection, corrected UTF-8 decoding and parsed successfully: OEM_OPTION_PRESENT=True ROW_ENABLED=true SWITCH_ENABLED=true SWITCH_CHECKED=false. No setting changed; only temporary UI evidence file created and removed. No user identifiers or full UI dump retained in this report.

VERIFIED_ON_DEVICE: normal Android return, unchanged lock/firmware, actual enabled OEM permission switch in OFF position. Prior standard bootloader-mode probe remains NO_FASTBOOT_OBSERVED. OEM permission has not been granted; actual unlock support, recovery acceptance and custom image execution remain BLOCKED. No further reboot, unlock, factory reset, partition change or flashing. Next step requires explicit user approval for any permission change and separate review for destructive unlock/installation.
