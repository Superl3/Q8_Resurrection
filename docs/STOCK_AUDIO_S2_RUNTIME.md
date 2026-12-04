# S2 runtime audio evidence — LGM-X800L / X800L20j

Complements [S2 initial evidence](STOCK_AUDIO_S2.md) and [stock baseline](STOCK_BASELINE.md). Captured 2026-12-04 (14:46–14:52 UTC). ADB UID 2000; user approved insertion, stock DAC UI toggle, playback and screen-off testing. No root, flashing, system property writes or lockscreen bypass.

## Headset / DAC state contract

| Observed state | /sys/class/switch/h2w/state | persist.audio.hifi_dac | settings get global hifi_mode |
|---|---:|---|---:|
| Disconnected | 0 | OFF | 0 |
| User-inserted ordinary 3.5mm headphone | 2 | OFF | 10 |
| Same headphone, stock Settings Hi-Fi Quad DAC switch toggled on | 2 | ON | 11 |

State before and after each snapshot matched. This is the observed state mapping for this device and headphone, not proof of the complete impedance-mode enum. Headphone impedance was not measured; no high-impedance test equipment available. No AUX or high-gain mode asserted.

## Playback experiment

Synthetic WAV fixtures: stereo, 45 seconds, peak <=0.04 FS. 44.1 kHz PCM16, 96 and 192 kHz PCM24; device transfer of all three verified by SHA-256. Stock LG Music AudioPreview resolved by PackageManager and launched with the exact local fixture URI. Media volume verified at 2/15 (initially 7/15); retained low for safety. No personal music read. Pause requested after each capture, later AudioFlinger showed all threads in standby.

| Input WAV | DAC | Screen | Active AudioFlinger/HAL thread | Active output | ALSA hw_params |
|---|---|---|---|---|---|
| 44.1k/16 | OFF | Awake | MIXER / DEEP_BUFFER 48k PCM16 | WIRED_HEADPHONE 0x8 | card0/pcm0p/sub0, S16_LE stereo, 48000 |
| 44.1k/16 | ON | Awake | MIXER / DEEP_BUFFER 48k PCM16 | WIRED_HEADPHONE 0x8 | card0/pcm0p/sub0, S16_LE stereo, 48000 |
| 96k/24 | ON | Awake | DIRECT 96k PCM_24_BIT_PACKED | WIRED_HEADPHONE 0x8 | no active readable PCM hw_params (91 closed) |
| 192k/24 | ON | Awake | DIRECT 192k PCM_24_BIT_PACKED | WIRED_HEADPHONE 0x8 | no active readable PCM hw_params (91 closed) |
| 96k/24 | ON | Asleep | DIRECT 96k PCM_24_BIT_PACKED | WIRED_HEADPHONE 0x8 | no active readable PCM hw_params (91 closed) |

AudioPolicy independently reported 96000/192000 and format 0x6 on DIRECT output. Active thread recent HAL writes (last write age: 18/19/6/3/33 ms respectively); 96/192/screen-off DIRECT threads had 311040/629760/529920 frames written respectively at capture. Screen-off snapshot had mWakefulness=Asleep and mHoldingDisplaySuspendBlocker=false, audio wake-lock suspend blocker true. These establish short-duration framework/HAL routing and activity, not analog output measurement, physical ES9218 sample clock, bit-perfect playback, deep SoC suspend or endurance. For 96/192, direct PCM clock remains BLOCKED; investigate actual kernel transport without permission bypass. DAC-OFF 96/192 comparisons were not completed because the device entered lockscreen after screen-off testing. Do not attribute DIRECT availability solely to DAC state.

## Local evidence index

All snapshot ZIPs verified CRC/member hashes; raw logs and controls local under evidence/S2 only.

| Capture directory | ZIP SHA-256 |
|---|---|
| 20261204T144634092316Z-connected-dac-off | c9fe5e6cb126feb803e40b042459f7dae7f4f99168bdc59b0f10c09be40f34df |
| 20261204T144800016095Z-playback-44100 | 06b08217f7413b8b394f418a8adfd7c262a0801681cb34713815c7e240e37647 |
| 20261204T145027791357Z-connected-dac-on | 4d42f45deb5af546c7ea22d0549ab800f4e2e25a53830ab14e0a5d5f71963dcb |
| 20261204T145053612483Z-playback-44100 | 8f1540ff72b70840b6f3ab3db951ec362e06513d4984e679dba6d8a98a77c24a |
| 20261204T145105730402Z-playback-96000 | 8277d82bec008093b575d217d83c384b9140f828552853985f6786192c32836a |
| 20261204T145118130291Z-playback-192000 | 55bf3dc1672609bd943a1b2dae78516a86699ce58a9ee07ff120df122ef62084 |
| 20261204T145132838768Z-playback-screen-off | 7144c63205977c792c3805bbac064dcee51facaa9e276a291d621ea4253e3de1 |

Each snapshot: 20 successful and 3 blocked probes; per-command times and hashes in local inventory. Control JSONs record exact playback commands and state. Three test fixtures remain on the device in /sdcard/Music/Q8ResurrectionS2; media volume 2/15, DAC ON, no playback active at last check. No user content deleted.

## Port requirements derived from evidence

- Preserve wired insertion/removal reporting, stock DAC state coordination, the ES9218 codec driver and associated machine-driver route.
- Implement and verify normal DAC toggle with actual audio routing; never merely set a UI property.
- Preserve 96/192kHz packed 24-bit DIRECT profiles as a target and test actual kernel transport and analog behavior separately.
- Preserve safe headphone gain; do not force untested high-impedance modes.
- Regression: 44.1kHz stock default path resamples to 48kHz; exact 44.1kHz output is an improvement target, not a verified stock capability for this player.
- Screen-off playback requires longer unplugged endurance, resume and power tests on the port.

Statuses: VERIFIED_ON_DEVICE (state transitions, short framework/HAL playback, 44.1k source -> 48k PCM); BLOCKED (physical 96/192k clock, restricted ALSA controls); NOT_EXERCISED (high impedance, AUX, DAC-OFF 96/192, bit-perfect/analog output and long-duration suspend).
