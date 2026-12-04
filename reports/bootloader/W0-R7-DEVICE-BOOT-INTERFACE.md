# W0-R7 — Live X800L boot interface observation

2026-12-05 KST. PR #12. Parent a423b31d340d84574d0a7648a2c6f4d615ec24e3. User requested direct progress rather than external inquiries and confirmed physical device operation was now possible. This pass includes a read-only live check and one standard, non-destructive bootloader-mode reboot request. Installation authorization remains denied; exact-model restore and W3 hardware safety remain unresolved. No factory reset, unlock command, OEM permission toggle, privilege escalation, partition read of contents, partition write, flashing, forced service mode or cross-model operation.

## Target selection and live baseline

Initially ADB listed multiple online/offline devices; no unqualified device operation was issued. Q8 was intermittently absent from ADB, but host PnP enumerated LG USB VID 1004 PID 631D, ADB Interface, USB Composite Device and WPD Q8. Following reconnection, the ADB descriptor and exact model check uniquely selected LGM-X800L. No serial, account, or other device identity is published.

The following were freshly observed using targeted read-only ADB (not merely reused S1 values):

| Property or observation | Value |
|---|---|
| ro.product.model | LGM-X800L |
| ro.product.device | anna |
| ro.product.name | anna_lgu_kr |
| ro.lge.swversion | X800L20j |
| ro.build.version.release | 8.0.0 |
| ro.build.version.security_patch | 2019-05-01 |
| ro.boot.hardware | anna |
| ro.boot.verifiedbootstate | green |
| ro.boot.flash.locked | 1 |
| ro.boot.veritymode | enforcing |
| ro.oem_unlock_supported | 1 |
| sys.oem_unlock_allowed | 0 |
| ro.bootmode | unknown |
| ro.boot.bootreason | empty |
| uname -r | 3.18.71-perf+ |
| shell identity | uid 2000, SELinux u:r:shell:s0 |
| global development_settings_enabled | 1 |
| service check oem_lock | found |
| service check persistent_data_block | found |
| settings get global oem_unlock_allowed / oem_unlock_enabled | null / null |
| battery capacity | 100 percent |

Boot aliases again observed: aboot sde6, boot sde1, recovery sde2, laf sda1. No block contents read. AOSP documentation states ro.oem_unlock_supported is a build-time declaration. This property and service presence do not prove that LG's bootloader accepts standard unlock commands, or that the OEM settings UI is usable. sys.oem_unlock_allowed=0 is an observed property, not proof about every independent permission source. No OEM setting was changed. Do not infer ability, entitlement or actual unlock.

## Standard bootloader interface test

Local MCP temporarily disconnected before the mode request. After recovery the guarded local helper was written and actually run. It uniquely identified the model, checked anna and exact 20j build, checked battery 100, verified zero existing fastboot devices, and issued only the standard targeted ADB bootloader-mode reboot. The command returned 0. The helper was set to poll for fastboot and Android return, query only standard capability fields on a recognized target, and return to normal Android if the recognized fastboot interface appeared.

Actual output:
- PREFLIGHT exact model/build, battery 100, zero existing fastboot.
- STANDARD_REBOOT_REQUEST exit 0.
- NO_FASTBOOT_OBSERVED android_online=false, saw_adb_absent=true.
- PROBE_EXIT=10. Approximate host runtime 37.92 seconds (35 second observation window). No fastboot query or reboot command was reached.

Subsequent independent host checks: fastboot device count 0; Q8 ADB descriptor count 0. Final PnP enumeration succeeded with 296 present device entries and zero entries matching LG/Q8, selected Qualcomm/Android USB IDs or related boot interface names. This is a filtered host observation, not proof of the physical phone state, an absent bootloader, or a brick.

Status: standard Fastboot access BLOCKED / NOT OBSERVED; Android return NOT CONFIRMED. User physically present must first inspect the Q8 display and return to ordinary Android via normal power-on if appropriate. If a service, recovery or reset prompt appears, do not select destructive options; obtain exact screen state. No further mode transitions or operations until return and model re-identification.

The local helper and output are under %LOCALAPPDATA%/Q8-Resurrection/w0-r7-device-check/standard_boot_mode_probe.py and standard-boot-probe.jsonl. Helper exercised once on actual device; no synthetic suite claimed. Host temporary disconnects were observed; no broad ADB server restart or unrelated-device operation performed.

## Next gate

1. Confirm device returns normally, firmware X800L20j and lock state unchanged. If not, stop all development device operations and establish the actual mode.
2. Inspect the ordinary OEM unlocking option in Developer options if available, without assuming the Android property is a bootloader authorization. A supported option or actual state change requires separate review before any destructive unlock. No unofficial or cross-model commands, no repeated reboot loop.
3. Exact-model LGUP DLL provenance from R6 remains verified, but compatible host application, restore acceptance and 20j restore coverage are unproven. Do not downgrade to 20a/10h or attempt to write boot/recovery/aboot/LAF solely on the basis of those files.
4. Diagnostic recovery must remain blocked until real authorization and independent recovery/safety gates pass. No new ROM or kernel build in this pass.

No external inquiry sent per user preference. No PR merge. R1-B01 remains BLOCKED. W1/W2 build evidence remains separate.

Reference: https://source.android.com/docs/core/architecture/bootloader/locking_unlocking
