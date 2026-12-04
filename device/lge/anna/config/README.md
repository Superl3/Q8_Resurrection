# Build gates
Status: BLOCKED. These files are intentionally absent, not dummy configs.

* board-verified.mk: M-reviewed A/B/C/D board settings; GPT/KDZ sizes and units, layout, boot header/offset/cmdline/DTB, kernel target, recovery fstab, SELinux, VINTF, shipping API/FCM, encryption and update strategy. Set all required BoardConfig variables; never use V20 defaults as placeholders. Establish actual non-A/B status and logical vendor layout before enabling OTA.
* product-verified.mk: reviewed source HAL modules, firmware, init/ueventd, package list, namespaces, permission XMLs, stock-calibration-derived files, vendor makefiles and compatible system/vendor linker namespaces. Use AOSP/Lineage source-built audio HAL as preferred path; integrate D's real DAC interface. Do not package the audited stock primary HAL simultaneously.

The build gate is not proof of review or safety; M must review the actual changes and provenance. No bypass variable. A separate E/F reproducible build and T device gate remain required.
