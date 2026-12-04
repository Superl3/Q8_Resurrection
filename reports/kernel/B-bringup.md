# B bring-up report
Base ec09080bb763c7b035afa41dc6fe319df8cca653; S evidence 585965cb8f5688ef709c449137b2fd3da99b92e7 (S PR #2 latest observed be8ef90b750ac532b14f7c275d257dc98b086eda). GitHub API observed on 2026-12-04 KST.
- STATIC_VERIFIED: official 22.2 branch, pinned kernel Makefile 4.4.302, GPLv2 COPYING, V20 common config, Kconfig and DTS target mapping, ES9218 source/Makefile matching mixer names. See docs/KERNEL_PORTING.md.
- IMPLEMENTED_UNTESTED: independent board-selection patch, identity fragment, DTB/config utilities, build script and synthetic tests until CI or local execution is observed.
- BLOCKED: exact stock GPL archive, KDZ/boot/DTB contents, board hardware config and anna DTS, compiler lock and kernel compile. Local build attempt: git ls-remote https://github.com/LineageOS/android_kernel_lge_msm8996.git refs/heads/lineage-22.2 returned 128, Could not resolve host: github.com. Local cross GCC and dtc/fdtget absent. No kernel checkout or compile occurred.
- NOT_EXERCISED: Android 15 build, all port hardware and boot. No adb, physical access, flashing or device-state changes.
- Next: run synthetic tests, obtain offline artifacts from A/S, complete evidence-based hardware patch, reference and anna compile, integration with C/D/E.
