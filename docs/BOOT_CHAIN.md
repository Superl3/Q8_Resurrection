# Boot chain
Owner: A. Status: BLOCKED (custom boot and recovery).
Initial A base: ec09080bb763c7b035afa41dc6fe319df8cca653. Merged S2 main: 1a54bae998d152f131c1bc57de8a485bb8ba26a9. Evidence: [S baseline at pinned commit](https://github.com/Superl3/Q8_Resurrection/blob/585965cb8f5688ef709c449137b2fd3da99b92e7/docs/STOCK_BASELINE.md).
 
## Observed on X800L20j (not inferred)
MSM8996 rev 3.1; Linux 3.18.71-perf+; green verified boot, enforcing verity, flash.locked=1. No useful vbmeta.device_state or secureboot property. Treat as locked.
| Partition aliases | Nodes |
|---|---|
| xbl/xblbak | sdb1/sdb2 |
| xbl2/xbl2bak | sdc1/sdc2 |
| aboot/abootbak | sde6/sde7 |
| boot | sde1 |
| recovery/recoverybak | sde2/sde3 |
| laf/lafbak | sda1/sda13 |
| devinfo | sdb6 |
Boot capacity 41943040 bytes; recovery 42467328 bytes. System 5863636992 bytes. No distinct vendor alias observed. Backup alias presence does not demonstrate fallback or A/B updates. No GPT offsets, boot image contents, fuse values or signature keys verified.

## Working model (hypothesis)
Qualcomm ROM -> early authenticated loader(s) -> aboot -> Android boot or recovery; LAF is a candidate download-mode branch. Actual ordering, trust roots, rollback checks, selection of backup partitions and LAF reachability are unknown. Green/enforcing is a runtime observation, not proof of each signature boundary or AVB version. Legacy dm-verity is plausible; do not assume AVB2 or a legacy header version until binaries are inspected. 

## S2 integration (stock only)
The merged [hardware matrix](HARDWARE_MATRIX.md), [S2 codec](STOCK_AUDIO_S2.md) and [S2 runtime](STOCK_AUDIO_S2_RUNTIME.md) establish es9218-codec binding, I2C address 0x48 and short-duration framework/HAL playback. They supply cross-checks for offline DT analysis, not evidence of unlock or recovery. Do not hardcode runtime I2C bus 6. No repeated stock audio probes. Q8-002 and BOOT-01 remain BLOCKED.

## Offline work
See FIRMWARE_MATRIX, UNLOCK_FEASIBILITY, RECOVERY_PLAN. Compare KDZ/DZ metadata, GPT per logical unit, component hashes, ELF headers and Android boot layout. Offset 40 in legacy Android boot headers remains ambiguous (DT size vs header version). Footer magic is not signature validation. Unknown format or missing image blocks complete analysis. Capacity checks are not authorization to install.

## Gate
No writes, unlocking, downgrade, cross-model loader, or device state transition. A does not access the device. M must approve a model-specific recovery strategy before any T test, and user approval is separately required. BOOT-01 remains BLOCKED.

## M1/S3 update
S3 X800L10h paired GPT verification: seven LUNs, 68/68 names and capacities match X800L20j live observations. KDZ V3 and DZ payloads verified offline. A implements legacy BootSignature verification against an embedded certificate; this does not establish OEM trust, actual rollback/fuse state or unlock. See STOCK_FIRMWARE and FIRMWARE_INVENTORY. S4 cross-version analysis pending. Six padded outputs are not flash images. BOOT-01 remains BLOCKED.
