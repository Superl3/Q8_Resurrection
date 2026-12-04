# C upstream inspection — 2026-12-04
Observed remote branch lineage-22.2 heads (GitHub branch API):
| Repository (LineageOS) | SHA | Last commit UTC |
|---|---|---|
| android | 05181905a9103bc867995b7fe95cac624ce7ec11 | 2026-11-03 |
| android_device_lge_msm8996-common | 45e3845fa4a663ee2ad9548fc590876a864ed3df | 2026-07-19 |
| android_device_lge_v20-common | 587a3fe64b091fea2040a9611563c997daf8726f | 2026-06-18 |
| android_device_lge_h990 | b01e2240af978a2cbf2d4843a30b04319f77abd5 | 2026-06-06 |
| android_device_lge_us996 | 56951d8ae20b95405c92136705cee9d8c3ff1cdd | 2026-06-06 |
| android_device_lge_h910 | 60f83a9150187a3ab2361f07c37cb9092a60c997 | 2026-06-06 |
| android_kernel_lge_msm8996 | d06f8fdaba1f951e917c71965605dd3fd4dc8734 | 2026-09-18 |
| android_tools_extract-utils | 3f351b85d09ac0160ee42130dff6b0c695333b86 | 2025-10-30 |

Reference URLs: https://github.com/LineageOS/android_device_lge_msm8996-common/tree/lineage-22.2 , https://github.com/LineageOS/android_device_lge_v20-common/tree/lineage-22.2 , https://github.com/LineageOS/android_device_lge_h990/tree/lineage-22.2 , https://lineageos.github.io/lineage_wiki/devices/h990/build/ .
Wiki documents h990 lineage-22.2 build support; branch existence is not proof of current OTA availability or anna support. Repository default branches for inspected LG trees/kernel were lineage-22.1; explicitly use 22.2, not default. Common device makefiles and extractor headers identify Apache-2.0; repository metadata does not establish all file licenses; kernel metadata NOASSERTION. Full per-file license and dependency review remains M/E work. Transitive common dependencies include hardware/lge, kernel/lge/msm8996, hardware/sony/timekeep and platform manifest components; their complete lock is not established here. No vendor mirrors selected.

Official wiki source additionally checked through GitHub: https://github.com/LineageOS/lineage_wiki/blob/main/_data/devices/h990.yml (and us996.yml, h910.yml). All three declare current_branch 22.2 and kernel 4.4. This is documented branch support, not confirmation of OTA delivery; no inference to anna.
