# Stock baseline — LG Q8 2017 LGM-X800L (anna)

## Evidence scope and provenance

- Capture: 2026-12-04 14:31:23.664754Z to 14:32:02.014578Z (23:31–23:32 KST).
- Collector v1.0; one authorized device, ordinary ADB shell uid 2000, SELinux shell context. Host ADB 37.0.0.
- Baseline as found, not a controlled freshly booted or suspend/playback benchmark. No root, reboot, flashing, settings writes or device-state changes.
- 151 records: 103 VERIFIED_ON_DEVICE (including two device gates), 46 BLOCKED, two STATIC_VERIFIED host probes. A successful probe verifies the observation, not hardware functionality. BLOCKED includes missing properties, paths, permission failures and partial results.
- Local archive: `20261204T143123664044Z-baseline/stock-evidence.zip`; SHA-256 `ef5360468cc6b6d85fddea054fb444eafac0216cab5e41460029b0bb8641d761`. ZIP CRC and member hashes checked. Raw logs, manifest, inventories, original proprietary configurations and private runtime information remain local. This document is a manually selected non-sensitive summary. Hashes below identify local log files, not original firmware binaries.
- Repository base: `d6cb2aa1ae906e736ecac19d4e804bac0e46a849`.
- This evidence applies to the sampled X800L, not automatically to X800K or any V20 variant.

## Identity

| Field | Observation | Source (ADB shell) |
|---|---|---|
| Model | LGM-X800L | getprop ro.product.model |
| Device | anna | getprop ro.product.device |
| Firmware | X800L20j | getprop ro.lge.swversion |
| Android | 8.0.0 | getprop ro.build.version.release |
| Patch | 2019-05-01 | getprop ro.build.version.security_patch |
| Build ID | OPR1.170623.032 | getprop ro.build.display.id |
| Fingerprint | lge/anna_lgu_kr/anna:8.0.0/OPR1.170623.032/191161746dab3:user/release-keys | getprop ro.build.fingerprint |
| Kernel | 3.18.71-perf+ | uname -r |
| SoC | MSM8996, SoC ID 246, revision 3.1 | /sys/devices/soc0/{soc_id,family,machine,revision} |
| GPU | Adreno 530; OpenGL ES 3.2 | dumpsys SurfaceFlinger |
| DT model | Qualcomm Technologies, Inc. MSM 8996 v3.x + PMI8996 MTP | /sys/firmware/devicetree/base/model |
| DT compatible | qcom,msm8996-mtp; qcom,msm8996; qcom,mtp | /sys/firmware/devicetree/base/compatible |

The generic DT model is not a board identification or complete DTB. SoC revision is not the PCB revision.

## Boot and partitions

Reported `ro.boot.verifiedbootstate=green`, `ro.boot.veritymode=enforcing`, `ro.boot.flash.locked=1`. `ro.boot.vbmeta.device_state` and `ro.boot.secureboot` did not return useful values. Treat the bootloader as locked; unlocking/recovery is untested. No bootloader or partition content was read or written.

Observed aliases under `/dev/block/bootdevice/by-name`:

| Alias | Block node |
|---|---|
| xbl / xblbak | sdb1 / sdb2 |
| xbl2 / xbl2bak | sdc1 / sdc2 |
| aboot / abootbak | sde6 / sde7 |
| boot | sde1 |
| recovery / recoverybak | sde2 / sde3 |
| laf / lafbak | sda1 / sda13 |
| system | sda14 |
| cache | sda15 |
| userdata | sda16 |
| persist | sda12 |
| modem | sde18 |
| devinfo | sdb6 |

`/proc/partitions` reports sda 30,912,512 KiB, boot 40,960 KiB, recovery 41,472 KiB, system 5,726,208 KiB, userdata 24,375,296 KiB. These are observed sizes, not flash instructions. No distinct vendor alias was present in the captured by-name listing. Mounts: /system on dm-0 ext4 ro; /data on dm-1 ext4 rw; /cache and /persist ext4 rw. The existence of /vendor files alone does not imply a dedicated vendor partition, Treble compatibility or A/B updates. No GPT sector offsets or rescue image verified.

## Display and peripherals

- `wm size`: physical 1440x2720; density 640. SurfaceFlinger/display service reports 1440x2720 at approximately 60 Hz.
- fb0: mdssfb_80000, virtual_size 1440,5440; fb1: mdssfb_70000, virtual_size 640,960. Framebuffer virtual dimensions are not physical panel dimensions. Main/secondary mapping and crop must be confirmed against DT/source; second-screen features are out of scope.
- GPIO/regulator class listings and I2C bus nodes readable; debug GPIO/regulator summaries blocked. No pin assignments inferred.
- /proc/bus/input/devices denied; touchscreen controller unconfirmed.
- Wi-Fi setting 1; Bluetooth setting 0; network interface names available locally. Chip/functional verification not performed.
- USB ADB/MTP enumerated on Windows after mode change (LG VID 1004, PID 61F9); OTG and microSD not exercised. USB/MMC sysfs probes yielded no usable result.
- Thermal zone names/values and battery service captured. As-found battery service: 22%, 3906 mV, 32.0 C, charging (status 2); this is not a calibrated battery or endurance test.

## Audio

Both AudioFlinger and AudioPolicy dumps captured successfully. Three observed mixer threads were in standby, 48000 Hz, 16-bit PCM. This is not active playback or a DAC capability measurement.

| Observation | Value |
|---|---|
| HAL filenames | /vendor/lib/hw/audio.primary.msm8996.so and /vendor/lib64/hw/audio.primary.msm8996.so |
| Vendor configuration paths | /vendor/etc/audio_policy_configuration.xml, /vendor/etc/audio_policy.conf, /vendor/etc/audio_platform_info.xml, /vendor/etc/mixer_paths_tasha.xml |
| DAC capability property | persist.lge.hifiquaddac=true |
| DAC state property | persist.audio.hifi_dac=OFF |
| DMB property | persist.audio.dmb_hifidac=false |
| Global setting | hifi_mode=0 |
| System setting | hifi_switch_touched=0 |
| Headset switch | /sys/class/switch/h2w = 0 |

The platform XML identifies SND_DEVICE_LGE_OUT_HEADPHONES_HIFI_DAC, _ADVANCED and _AUX with backend identifiers headphones / tert-mi2s-headphones and interface SEC_MI2S_RX. The mixer XML names Es9218 Bypass and Es9218 NORMAL_HARMONIC, ADVANCE_HARMONIC, AUX_HARMONIC; routes headphones-hifi-dac, headphones-hifi-dac-advanced, headphones-hifi-dac-aux and corresponding headphones-hifi-dacdop routes. These are identifiers observed in configuration, not a validated physical signal chain, electrical threshold, amp mode, chip ID or DoP playback claim. No configuration payload or register values are published.

`/proc/asound/devices` and per-PCM hw_params were readable (card 0 paths; observed closed streams); `/proc/asound/cards`, `/proc/asound/pcm` and execution of `tinymix` were denied. No access bypass attempted. Exact codec driver binding and runtime controls still need evidence.

## Performance snapshot

- Android meminfo Total RAM 3,868,724 KiB, Free RAM 1,555,386 KiB, Used RAM 2,076,861 KiB, Lost RAM 248,225 KiB; ZRAM capacity reported 1,442,320 KiB.
- CPU frequencies at one snapshot: CPU0/1 307200 kHz; CPU2/3 2150400 kHz. Uptime 2813.57 seconds.
- This was a USB-connected, as-found snapshot, not a freshly booted, controlled idle or music workload. Running services and local raw logs are not published.

## Evidence index (local log SHA-256)

| Log ID | SHA-256 |
|---|---|
| firmware/prop_ro.build.fingerprint | fe88351409b919e5016a2f1c1edc343e8c372ca327e5c941f9bf7c6b2d373fab |
| firmware/soc | b4b61a0f86ed83f9d6eab84d8f6c77811e787493d4eb71b87d233a1ac6ab5167 |
| partition/by_name | 2cfc142389bf2dd1458f5358ba75e4a5ce66cd46c931bb014169b6cd1dc89f98 |
| partition/proc_partitions | 2295729362a9292b872a949438156592f4994a567b16a8f8a89b647165332659 |
| partition/mounts | 3e7dc50e336743f55bf97c403dc51f8af9d8519af880f10b5023dec1902de7aa |
| hardware/display_size | dec167ce8338626ca5f47c8ae48932ce0456eed5b237b2584af420aea8cdca9d |
| hardware/fb0_size | 658d805b978d0e55b0214da73c54245b4e0722e422bed26423bc05a94db65e73 |
| hardware/fb1_size | 011c4bf5b61d6cf19885afc6b524a102586745023ccc3a39d49b52a0dc1ed7ce |
| audio/dac_props | 00924cd4b4f4ed628f77fa1612a4dd7db56482fc08960d56628763ef11c402bf |
| audio/dac_settings_global | 360be849337e2e59e0726bc27cabfa802fa70e0eabbceca62ab5a1dd0f4ff89b |
| audio/vendor_audio_platform_info.xml | d7dfe65c8cbd15a23b5ab9793cc25bd767584ed63538b95aa7b6857eda814ce8 |
| audio/vendor_mixer_paths_tasha.xml | 3f9d6a057c8a3139f878f80b3b37bea057fb584388798187376a477dfdb23dc9 |
| audio/audio_flinger | 5986293012da078c982901f7a5304347045fc87ce8ccde22ae4662184b4d3e40 |
| audio/audio_policy | e403843a391247806748cf8cd3e60461215b7a9d1e83e24486cc8004816abf1b |

Manifest path convention: raw_logs/<group>__<id>.txt. Per-probe UTC times, command, exit code, access, failures and hash are in local manifest.json.

## Follow-ups and status

- Stock read-only baseline: VERIFIED_ON_DEVICE for the specific observations above.
- Headset insertion/removal, DAC OFF/ON, impedance, playback sample rates, idle benchmark and screen-off playback: NOT_EXERCISED. Separate approval for state-changing tests required.
- Firmware image extraction, boot chain recovery/unlock, actual ROM/kernel build: outside this session; BLOCKED or NOT_EXERCISED as appropriate.
- Do not treat X800L and V20 as interchangeable. No flashing or build verified.
