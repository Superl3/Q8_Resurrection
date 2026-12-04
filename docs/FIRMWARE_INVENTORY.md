# S3 firmware inventory

The [public JSON](../reports/firmware/X800L10h/inventory.json) lists 51 extracted image hashes, 68 GPT rows, 7 LUNs, 8 DTB candidates and selected file names/hashes; [SHA256SUMS](../reports/firmware/X800L10h/SHA256SUMS) names local artifacts only. Full KDZ/DZ metadata, images, DTS, kernel, configurations and binaries are local only. No raw dumps or proprietary payloads in Git.

## Local storage and references

Windows root: `%LOCALAPPDATA%\Q8-Resurrection\firmware\X800L10h-s3\`.
- `extracted/`: KDZTool images and components, metadata.json (local only).
- `firmware-public-inventory.json`: full local validation record incl. chunk metadata (despite name, not published verbatim).
- `boot-analysis/`: boot-inventory.json; 4.boot-dtb.json, 4.recovery-dtb.json, 0.laf-dtb.json; 4.boot-dtbs/ (8), 4.recovery-dtbs/ (8), 0.laf-dtbs/ (8); dts/ (8 decompiled candidates + warnings); 4.boot-sections/, 4.recovery-sections/, 0.laf-sections/ (kernel/ramdisk, selected init/fstab); 4.boot-sections/kernel-uncompressed.bin and kernel-config.txt.
- `system-file-inventory.json`, `SYSTEM_SHA256SUMS`: full system-tree inventory; 4,860 regular files, 1,294 directories, 230 symlinks, ELF32 1,510 and ELF64 1,197. Two files originally unreadable in host tree are in supplemental-system-files/ (see local_copy fields).
- `subsystem-inventory-local.json`: candidate file groups (audio 80, GPU 43, DSP 22, Wi-Fi/BT 68, init/fstab/VINTF filename group 1). Regex groups are leads not dependency closure; ramdisk init/fstab separately indexed. No VINTF compatibility asserted.
- `s3-comparison.json`, `public-summary.json`, `S3_SHA256SUMS` (214 local output entries), public-SHA256SUMS. Full local system tree in WSL Ubuntu-24.04: `~/q8-resurrection-stock/X800L10h-d395e950/system-tree` (same default WSL user used for extraction; UNC via wsl.localhost). Do not follow absolute symlinks into host system when analyzing. For the two supplemental files, use local_copy instead of original tree path.

System root has vendor directory, 1,277 vendor files. Vendor ELF machine codes: ELF32 ARM=768, ELF64 AArch64=307, ELF32 164 (Hexagon)=34. This verifies headers only, not complete ABI/link dependency closure. GPU a530 firmware, DSP/adsprpc/rfsa and wireless candidates indexed. Modem image preserved; DSP partition/file layout may differ from filesystem. No separate vendor.img.

## Image geometry caution

Actual GPT sizes: boot 41,943,040 B, recovery 42,467,328 B, system 5,863,636,992 B, userdata 24,960,303,104 B. 4096-byte sector geometry validated on all seven primary/backup pairs. A GPT entry can lack a DZ payload; this is not a zeroed partition or a missing device partition. All decoded payload ranges fit the associated GPT capacity. KDZTool expands DZ span counts into padding; six images (0.factory, 0.laf, 0.rct, 1.xblbak, 2.xbl2bak, 4.msadp) exceed corresponding GPT capacities. PrimaryGPT images for LUN 3/5/6 include padding too. Preserve original extractor outputs; do not treat them as exact partition-sized or installable images. Never truncate blindly or use on device.

## Audio evidence locations (relative to WSL system-tree)

`lib/hw/audio.primary.msm8996.so` (ARM32, 358848 B), `lib64/hw/audio.primary.msm8996.so` (AArch64, 347200 B), `etc/audio_platform_info.xml`, `etc/mixer_paths_tasha.xml`, `etc/audio_policy.conf`, `etc/audio_policy_configuration.xml`, `vendor/etc/audio_output_policy.conf`, `etc/acdbdata/{Bluetooth,General,Global,Handset,Hdmi,Headset,Speaker}_cal.acdb`. DAC normal/advanced/AUX/DoP route identifiers, Es9218 and SEC_MI2S_RX/tert-mi2s-headphones found; static 96/192k DIRECT identifiers. X800L20j has corresponding identifiers but different config/HAL locations and HAL byte sizes. No binary compatibility inferred; S1 raw-log hashes are not equivalent to file hashes. S2 runtime PCM/direct evidence remains separate.
