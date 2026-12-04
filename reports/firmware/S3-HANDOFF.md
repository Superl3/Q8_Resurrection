# S3 handoff to A–E

Base 1a54bae998d152f131c1bc57de8a485bb8ba26a9. No device access. Use immutable X800L10h KDZ hash d395e95028df9dd01216e7b64544a6b86fd7edb0d38e4a6a2204801911e0a4b1. Do not conflate X800L10h with X800L20j or use Android 7 as target OS.

| Session | Inputs (local relative paths under firmware/X800L10h-s3) | Acceptance/limitations |
|---|---|---|
| A | extracted/{4.boot,4.recovery,4.aboot,0.laf,1.xbl,2.xbl2}.img, all *.PrimaryGPT.img and *.BackupGPT.img, metadata.json, firmware-public-inventory.json, boot-analysis/boot-inventory.json | CRCs and sizes validated, 68/68 stock names/capacity; signatures and rollback/recovery not verified; oversized padding flagged. |
| B | boot-analysis/4.boot-dtbs/, dts/, 4.boot-sections/kernel.bin, kernel-uncompressed.bin, kernel-config.txt, 4.boot-dtb.json | Compare board candidates against S1/S2 and source; SW49407, ES9218 properties available; actual DTB selection unresolved. |
| C | full WSL tree (see inventory doc), system-file-inventory.json, SYSTEM_SHA256SUMS, supplemental-system-files/, boot-analysis/4.boot-sections/ramdisk-selected/ | ARM32/AArch64/HVX-related ELF headers and file hashes; preserve original ext4 as metadata authority; check dependencies and 20j version separately. |
| D | system-tree/etc/{mixer_paths_tasha.xml,audio_platform_info.xml,audio_policy.conf,audio_policy_configuration.xml,acdbdata/}, system-tree/lib*/hw/audio.primary.msm8996.so, vendor/etc/audio_output_policy.conf, subsystem-inventory-local.json | Same normal/advanced/AUX/DoP and DIRECT leads as S1; ALSA runtime evidence is from S2, not KDZ. |
| E | tools/firmware/s3_validate.py, s3_reproduce.py, X800L10h/inventory.json, SHA256SUMS; local S3_SHA256SUMS and original S1/S2 manifests | Pin tool/source SHAs, use offline read-only pipeline. V3/DZ2.1/zlib supported and validated on 10h; 20j absent and untested. |

Full local roots and references: [FIRMWARE_INVENTORY](../../docs/FIRMWARE_INVENTORY.md). Original files never enter repo or CI. Request additional exact file/analysis by relative path, firmware SHA and desired fact. The public report contains no personal identifiers, raw logs, firmware bytes, proprietary config payloads or full DTS. M owns shared interface changes; no modifications to A–E implementation or shared status matrices.

## Reproduction

A tools source checkout at eb3d447bf01250745bcf48bc5ebb3a93e81628e6 and KDZTool at 351ad212458fd1b9599f0dd9cb829b271275f7d4. A synthetic tests 10+6 PASS. Build pinned KDZTool with CMake (per A workflow) or g++ C++17/zlib/zstd, then run the offline helper:
```sh
python3 tools/firmware/s3_reproduce.py --help
python3 tools/firmware/s3_reproduce.py /local/X800L10h_00_0202.kdz /local/new-s3 \
  --sha256 d395e95028df9dd01216e7b64544a6b86fd7edb0d38e4a6a2204801911e0a4b1 \
  --md5 c926dececa7b507a979eedaac084c7a5 --build X800L10h \
  --extractor /local/pinned/kdz-tool --a-tools /local/pinned/A-checkout
```
The helper invokes independent verification, A boot/DTB tools, and optional debugfs tree inventory. It does not reconstruct signed images or select a board. For 20j use separately verified hashes, actual build label and a new output directory. Unsupported headers/compression stop safely. Local additional kernel/ramdisk/DTC and comparison helpers used on 10h are in `%LOCALAPPDATA%\Q8-Resurrection\s3-work\`; these initial helpers are 10h-specific. Full 20j validation, actual hardware port and exact filesystem metadata restoration are untested.
