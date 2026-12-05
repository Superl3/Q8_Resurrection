# W0-R5 — LG generation boot authorization precedents

Date 2026-12-05 KST. Parent 6e302ebdb7a0c5e0baa3a95d377074dadc114629, PR #12, integration/bringup target d230a48c569d28e6715d0af0188471b55a0ba300.

## Scope and decision

User requested a wider historical comparison beyond V20 to establish a path to an ANNA custom recovery/ROM. No device access, exploit implementation/execution, cross-model loader substitution, writes, downgrade, EDL or flashing. 20j download retry excluded per preceding request. R1-B01 remains BLOCKED. Do not infer a new exact-target authorization path from successful adjacent models. R1-B02 remains a bounded documentary candidate assessment, not a vulnerability determination.

Ultimate requirement is verified execution of an independently built exact-model boot/recovery image with independently established stock restore coverage. Official bootloader unlock is one route; root access, stock signed firmware installation, fastboot transport, and recovery image construction are distinct capabilities. Lineage Recovery can be used instead of TWRP when a compatible recovery and authorization exist.

## Generation comparison

| Family | Historical precedent | Documentary scope and disposition for ANNA |
|---|---|---|
| G3 F400 / D855 | Bump and model-specific TWRP | TeamWin explicitly documents dependency; older SoC and boot implementation. Historical only; not portable. |
| G4 F500 / H815 / others | UsU or historical official unlock | LGgFour recovery source lists Korean F500 and other UsU variants. Genuine recovery project precedent, different MSM8992 chain. |
| V10 | Selected historical official unlock variants | Legacy precedent, no exact Q8 entitlement. |
| G5 H850 / H830 / RS988 | Historical official or variant-specific authorization; current ROM builds | TWRP and Lineage docs distinguish supported devices; historical unlock service ended. A recent secondary H850/H860 claim lacks independent primary reproduction and is not a validated route. |
| V20 US996 / US996D / F800L | Official and DirtySanta/engineering variants | US996D verified in Lineage documentation; F800L historical thread URL indexed but original XDA body inaccessible in this pass. No exact X800L applicability. |
| G6 H870 / H870D / H873 | Official and engineering variants | Primary Lineage docs and actual source at lineage-22.2 confirm distinct profiles. Strongest new source-level evidence, no ANNA compatibility. Android 8 stock base required by installation docs is not proof that the initial unlock was achieved on Android 8. |
| V30 H930 / US998 / H932 | Official and historically variant-specific unofficial methods | Later MSM8998 family. Community reports are reference, not portable. |
| G7 and later | Engineering variants reported, Lineage device pages | Different later generation; no exact ANNA support inferred. |

Official new LG unlock-key issuance ended 2021-12-31. Adjacent carrier SIM/FRP service claims do not imply bootloader authorization. No exact X800L/X800K/H970/L-01J or V34 custom-boot success independently verified in this pass. Original W0/R2 had already identified G6 and the related-model candidates; the new result here is direct verification of actual current Lineage source profiles, not discovery of G6 itself.

## Fresh pinned source verification

All five repository lineage-22.2 branch heads and actual BoardConfig files fetched from GitHub in this pass:

| Repo under LineageOS | Commit | BoardConfig blob SHA |
|---|---|---|
| android_device_lge_g6-common | d2fe3874aa922c970d54c8ae984465f745bd3493 | 34a6763caf693e82f73da99835826c003daaaadf |
| android_device_lge_h870 | 6ebf323dfc90697dd2dbbf051f959e516f405dc4 | 0f0a39e322959457e00f1832c251c55f3f5f328c |
| android_device_lge_h870d | c8ce630599b78571563912e0f11ed12bc3d13935 | 955e3fc67a5bddc5369c8b65f6e0c19eab3d9e8b |
| android_device_lge_h873 | e24b748b1301a59b9ff12b9ab55eb5e56b145ffe | 8b00347816e037a3b10dcd6693770b2e948fafb5 |
| android_device_lge_us996d | 917e30b6d49bde18d334a88c9f7868cbf0feea03 | a83541f75fa53afad8712e408db09741668eac42 |

G6 common inherits MSM8996 common, adds lge_lucye_common.config. H870/H870D/H873 each inherit G6 common and select distinct kernel fragment, OTA assertion and vendor configuration. Their partition size overrides match each other. G6 common recovery size 41943040 differs from ANNA's observed 42467328 bytes; equal boot size 41943040 is not image compatibility.

Kernel source independently fetched at existing S4 lock d06f8fdaba1f951e917c71965605dd3fd4dc8734. File paths arch/arm64/configs/vendor/lge/<variant>.config:

| Variant | Git blob SHA | Verified profile fact |
|---|---|---|
| h870 | 55bbc0865b1f9b10d9318cd6dc8263463a4fc490 | LUCYE_GLOBAL_COM, ordinary Wi-Fi config |
| h870d | 8ccfcf5d9a55c387958dbffdca07007615f415b0 | DIRTY SANTA G6 modem/boot metadata correction enabled |
| h873 | ccbe09f51a28e77b426e4a077783e1bfc1033f04 | LUCYE_GLOBAL_CA, engineering-loader-related modem/boot metadata correction; source comment explicitly refers to G600L engineering bootloader |
| us996 | 085dd5233e8cbb5c1958dd39b3d5412a904de03b | LGE_DIRTY_ABOOT_FIXUP disabled |
| us996d | 02e1980efb29fd5019078f306f22f20dc93dc92b | LGE_DIRTY_ABOOT_FIXUP enabled |

Source proves that after authorization, engineering-boot variants have real device/kernel integration differences; it does not prove which unlock steps worked, how loaders were authenticated, or that an ANNA loader can be derived from those variants. Do not copy model identity, radio parameters, modem settings or foreign loader binaries. A new ANNA engineering boot profile is only justified after genuine exact-model boot authorization evidence, and is not implemented here. No new binary measurements; prior S3/S4/R4 hash evidence is reused as such.

## Prioritized next evidence

1. Exact-model supported custom-image authorization or documented legitimate engineering service entitlement for ANNA. Ask official support or relevant device maintainers for exact model/build evidence and authorized recovery experience. No request for leaked keys, unrelated device loaders or unauthorized access. Treat absence of evidence as UNKNOWN, not impossible.
2. Independently establish exact-model stock recovery with existing verified 10h/20a materials, matching tool/DLL provenance and documented compatibility. Do not assume stock restore works with 20j or that an intact LAF survives early loader failure. Separate user approval and M-reviewed recovery plan required before mode transitions or device operations.
3. Once a valid authorization route and rescue are established, prioritize exact ANNA diagnostic/Lineage recovery image and distinct kernel identity verification before feature-rich Android 15 installation. A build is not a successful boot.
4. Maintain offline W1/W2/W3/W4 source work only under M's bounded policy. No change to boot gate or install authorization. No device test, new CI run, source implementation, inquiry submission or merge in R5.

## References

- TeamWin G3 Korea: https://twrp.me/lg/lgg3korea.html
- TeamWin G4: https://twrp.me/lg/lgg4.html
- G4 recovery repository: https://github.com/LGgFour/android_device_lge_g4_recovery
- LG unlock service closure report: https://9to5google.com/2021/12/06/lg-bootloader-unlock-program-closing/
- Lineage H870 installation: https://lineageos.github.io/lineage_wiki/devices/h870/install/
- Lineage H873 device: https://lineageos.github.io/lineage_wiki/devices/h873/
- H873 installation mirror: https://razorloves.github.io/lineage_wiki/devices/h873/install/
- Lineage H932: https://lineageos.github.io/lineage_wiki/devices/h932/
- Lineage G710ULM: https://lineageos.github.io/lineage_wiki/devices/g710ulm/
- Pinned kernel profiles: https://github.com/LineageOS/android_kernel_lge_msm8996/tree/d06f8fdaba1f951e917c71965605dd3fd4dc8734/arch/arm64/configs/vendor/lge
- Prior W0, R2, R3, R4 and docs/RECOVERY_PLAN.md (exact target status).
