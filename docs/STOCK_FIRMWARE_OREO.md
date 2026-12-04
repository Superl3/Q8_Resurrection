# S4: X800L20a stock Oreo firmware

Target is LineageOS 22.2 / Android 15. X800L20a is an offline reference; live stock remains X800L20j. No device access, downgrade, unlock or flashing.

- Main baseline: 5630d137f0840e175a5a0065be1259c64c4ffa01. S3 PR #8 merged; original head b1668d033222c781913ed0f348f9b96e7424b457 preserved by fast-forward.
- KDZ X800L20a_00_0828.kdz: 2,676,428,393 bytes, catalog MD5 aec1349bc737ecaf46714c1986e62275 MATCH, SHA-256 ccbc51bd8a3db3b7b2b0df2f0dc212255417e976b09c1c29cdaba80c3075314d. RAR was observed at start but absent at finalization; archive hash not verified. KDZ independently verified; no archive re-extraction.
- Embedded DZ SHA-256 e306a7c6fdc6ab4f5de0fbe34f3680f5b31cf1cf1a9730febc02864484c0b61b. KDZ V3 / DZ 2.1 / zlib, internal LGM-X800L / X800L20a / anna_lgu_kr / Android 8.0.0 / UFS. build.prop SDK 26, patch 2018-08-01; fingerprint lge/anna_lgu_kr/anna:8.0.0/OPR1.170623.032/1824012197543:user/release-keys.
- Existing S3 pipeline s3_reproduce.py, KDZTool 351ad212458fd1b9599f0dd9cb829b271275f7d4 and A tools eb3d447bf01250745bcf48bc5ebb3a93e81628e6: full real execution EXIT 0. DZ header/data hashes match; 106/106 decompressed payloads, MD5 and CRC32 verified. 51 image files, 7 primary/backup GPT pairs, 68 entries; all live 20j partition names/capacities match. Six padded images exceed GPT capacity as in S3, decoded payloads fit. Not installable images.
- anti_rollback_ver=0 and signed_security=Y are package fields, not OEM signature/fuse verification.
- System tree: 7280 files, 413 symlinks, 2169 dirs, 1928 ELF32, 1677 ELF64, no unreadable files. debugfs ownership warnings 9449; original ext4 is authority for mode/ownership/SELinux metadata.

## Local paths

Windows root %LOCALAPPDATA%/Q8-Resurrection/firmware/X800L20a-s4. Original KDZ in parent. extracted/ images and private metadata; boot-analysis/ carved DTBs; comparison/boot-v2/ final boot diff, DTS, kernel and ramdisk sections (supersedes retained comparison/boot/ draft); comparison/vendor/ full system-file-inventory-complete.json, vendor-diff.json and SYSTEM_SHA256SUMS; comparison/upstream.json and details.json. Full WSL Ubuntu-24.04 native tree: ~/q8-resurrection-stock/X800L20a-ccbc51bd/system-tree (same default user). Never follow absolute firmware symlinks into host paths.
Local S4_SHA256SUMS: 300 output entries, SHA-256 36a7ce412e9afadaa167b1f3d20c53758f09660b5c4cd1b6a9d6abb79c511130; all 51 images rehashed and matched finalization. System tree has separate file hashes. S3_SHA256SUMS from reused pipeline is historical.
Public reports: [X800L20a](../reports/firmware/X800L20a/), [version diff](FIRMWARE_VERSION_DIFF.md), [handoff](../reports/firmware/S4-HANDOFF.md). No proprietary payloads, raw logs, full DTS/XML or user identifiers committed.

STATIC_VERIFIED: offline integrity and comparisons. BLOCKED: OEM signature/fuse, board selection, 20a IKCONFIG, 20j complete firmware, Android 15 ABI/symbol resolution, recovery and physical DAC clock. NOT_EXERCISED: ROM build/boot, device tests, impedance/endurance.
