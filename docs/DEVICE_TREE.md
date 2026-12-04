# C — anna device tree
Base ec09080bb763c7b035afa41dc6fe319df8cca653; stock evidence 585965cb8f5688ef709c449137b2fd3da99b92e7 (read directly, not a development base).

## Layout and scope
The registered product lineage_anna uses ARM64/ARM, MSM8996, LGM-X800L identity, full AOSP + Lineage mobile base without adding GApps or telephony-specific product inheritance. Stock reported 640 dpi; Android-reported physical 1440x2720 includes uncertain secondary region, so no forced crop or main panel size. A 4 GiB heap profile is a starting candidate, not a measured performance gain. No V20 fingerprint spoof. X800K not asserted.

Partition observations (KiB; not BoardConfig settings): boot 40960, recovery 41472, system 5726208, userdata 24375296. /system and /data are ext4 dm devices, cache and persist ext4. No independent vendor alias observed. V20 has 41943040-byte recovery (anna observation 42467328 bytes), the same observed system size (5863636992 bytes), different observed userdata size and board cmdline. Do not use those settings. Legacy system/vendor layout is a candidate, not Treble proof; determine TARGET_COPY_OUT_VENDOR, system_ext/product placement, ramdisk/first-stage mounts and image size after GPT/KDZ/AOSP build investigation. No repartitioning or OTA until A/M establish contract. No bootloader changes.

## Source reuse
Review msm8996-common Android.bp/Android.mk, audio_service, graphics packages, power/health/thermal, Wi-Fi/BT, USB, suspend, rootdir, sepolicy and shims individually. V20 v20.mk adds DAC control and amplifier packages but also elsa kernel, V20 mixer, lights, radio, IR, fingerprint, thermal and display-specific behavior. Do not inherit it wholesale. msm8996.mk additionally installs camera, NFC, GPS, RIL, sensors and V20-derived vendor files; selectively reuse via reviewed product-verified.mk. Keep firmware/thermal/power dependencies until proven safe to omit; no second-screen UI, no dummy hardware service. No GApps, performance claims or battery tweaks. Keep Wi-Fi, BT, charging, storage/OTG, touch/display and DAC as release gates.

## Required integration
A: exact boot header/GPT, recovery fstab, OTA and encryption contract. B: kernel target/DTB, active display geometry, panel/touch, storage, USB and thermal/power paths. D: source audio HAL, amplifier/plugin, DAC service, mixer and SEPolicy. E: manifest, source locks, build logs and VINTF checks. M: approval and coordination. Product and BoardConfig exist but explicitly fail closed; rootdir/sepolicy/vintf references are intentionally not activated.

## Status
Product and gate IMPLEMENTED_UNTESTED until host checks; Android build BLOCKED, device NOT_EXERCISED. Neither a recovery nor a boot image was built. See reports/device-tree and requests.

## S2 update
Main 1a54bae998d152f131c1bc57de8a485bb8ba26a9 merged without force; source evidence docs/STOCK_AUDIO_S2.md and docs/STOCK_AUDIO_S2_RUNTIME.md supersede the initial audio snapshot. ES9218 at I2C address 0x48 and bound es9218-codec, msm8996-asoc-snd/tasha codec observed; no hardcoded bus number. C implements the scoped DIRECT policy and candidate source-HAL/service/SELinux make fragments under device/lge/anna/audio/. A third reviewed audio contract is required; all boot/partition gates remain. See C-003 for coordination. Physical DAC clock and all port behavior still unverified.
