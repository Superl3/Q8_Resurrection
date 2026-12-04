# S3: stock firmware evidence — X800L10h

Target remains LineageOS 22.2 / Android 15 on X800L. X800L10h Android 7 is **offline evidence only**; no downgrade, flashing, device access, or installation authorization. The active stock reference remains X800L20j Android 8 (S1/S2).

## Provenance and status

- Base main: `1a54bae998d152f131c1bc57de8a485bb8ba26a9`; A PR #5 tool source `eb3d447bf01250745bcf48bc5ebb3a93e81628e6`; KDZTool upstream `351ad212458fd1b9599f0dd9cb829b271275f7d4`.
- Capture/analysis 2026-12-05 KST. User-supplied local archive, extracted exactly one KDZ member, ZIP CRC checked. KDZ `X800L10h_00_0202.kdz` 2,959,232,147 bytes; catalog MD5 `c926dececa7b507a979eedaac084c7a5` MATCH. SHA-256 `d395e95028df9dd01216e7b64544a6b86fd7edb0d38e4a6a2204801911e0a4b1`. ZIP SHA-256 `64fc76235849255f25fd363a6771fe1aa2af4a236e201704c58d18b5ba3d3e1b`. Embedded DZ SHA-256 `d212c43443d516e25a319eabbb378d984d1351b059fb2ebc7183b1c0be5e05a4`.
- Actual KDZ V3 magic 0x25223824. A's V1/V2 parser deliberately refused it; 16/16 existing synthetic tests still passed. Pinned KDZTool built with g++ C++17, zlib/zstd runtime and locally unpacked Ubuntu development headers; no system package install. Extract mode with full verification, no repacking. Earlier dependency download 404, temporary directory lifecycle, and command quoting failures resolved using local workspace and explicit available zlib package version.
- DZ 2.1, zlib, LGM-X800L, X800L10h, anna_lgu_kr, UFS. Independent DZ header/data MD5 match; 103/103 decompressed chunks equal extracted ranges, raw MD5 and CRC32 match. 51 image files including primary/backup GPT copies. All seven LUNs primary and backup GPT header/entry CRC match at 4096-byte sectors; 68 named entries.
- OEM signature/fuse validation not performed. DZ reports anti_rollback_ver=0 and signed_security=Y; these are package metadata only. Do not infer real rollback eligibility or OEM authenticity.

## Comparison with S1/S2 X800L20j

| Observation | X800L10h static | X800L20j live |
|---|---|---|
| Android / patch | 7.0 / 2018-02-01 | 8.0 / 2019-05-01 |
| Kernel | 3.18.31-perf-g6a8f023-00012-g0a26d59 | 3.18.71-perf+ |
| Product | anna_lgu_kr | anna_lgu_kr |
| Partitions | 68 GPT name/capacity rows | 68/68 exact name and size matches using captured by-name and /proc/partitions |
| DAC | DT compatible dac,es9218-codec, reg=0x48, status=ok | bound es9218-codec at runtime 6-0048 |
| Audio HAL | /system/lib/hw and /system/lib64/hw | /vendor/lib/hw and /vendor/lib64/hw |
| DAC config | /system/etc/audio_platform_info.xml and mixer_paths_tasha.xml | /vendor/etc equivalents |
| Playback | static DIRECT 96/192k identifiers | short live framework/HAL DIRECT 96/192k on; physical clock remains unverified |

Partition matches establish name and capacity only, not identical GPT offsets or bytes, bootloader versions, or firmware compatibility. No separate vendor GPT partition in either evidence. X800L20j KDZ absent; no byte-for-byte firmware comparison.

## B/D hardware leads

Boot/recovery/LAF contain the same 14,101,271-byte kernel area; extracted kernel SHA-256 8db9b451f08522a87abab8ec639046534f0e88ee8f5d5bb230faeca4990c0270. Legacy LZ4 decompression produced 22,846,976 bytes and embedded IKCONFIG. Local config includes CONFIG_MACH_MSM8996_ANNA, ANNA_KR, ANNA_LGU_KR, CONFIG_LGE_TOUCH_LGSIC_SW49407, CONFIG_WCD9335_CODEC, CONFIG_SND_SOC_MSM8996=y. CONFIG_SND_SOC_ES9218P not set is not evidence that ES9218 is absent. Eight distinct FDT candidates recur in boot/recovery/LAF. Four have msm-id 246,196609; four 305,65536. Board IDs 776,1544,1800,3080 with second cell 0. All eight decompile with dtc; each emitted 260 warnings. SW49407 command/video DSC DSI panel identifiers present. All eight include /soc/i2c@757a000/es9218-codec@48; properties dac,ear-dbg; dac,hph-sw; dac,power-gpio; dac,reset-gpio; lge,skip-auto-mute. Actual board/selected DTB and GPIO electrical semantics remain unresolved. Do not hardcode live I2C bus number.

## Scope and blockers

All findings STATIC_VERIFIED for offline data only. S1/S2 remain VERIFIED_ON_DEVICE for specific runtime observations. Actual Android 15 build/boot, physical DAC clocks, impedance behavior, OEM signature and recovery remain BLOCKED or NOT_EXERCISED. The extraction tree is a research copy, not a fidelity-preserving filesystem rebuild. Six extracted images have oversize zero/gap padding compared with GPT; no flash use. Read-only debugfs rdump produced ownership warnings; two inaccessible local copies were separately dumped and hashed. Original filesystem mode/ownership/SELinux xattrs are not certified by the tree. Keep original ext4 for authoritative metadata. See [inventory](FIRMWARE_INVENTORY.md), [handoff](../reports/firmware/S3-HANDOFF.md) and [public manifest](../reports/firmware/X800L10h/inventory.json).
