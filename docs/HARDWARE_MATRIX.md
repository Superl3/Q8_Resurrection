# Hardware matrix
Owner: S/B; M reviews shared changes. Reference stock device: LGM-X800L / anna / X800L20j. Evidence: [baseline](STOCK_BASELINE.md), [S2 codec](STOCK_AUDIO_S2.md), [S2 runtime](STOCK_AUDIO_S2_RUNTIME.md), captured 2026-12-04; original S evidence commit 3dfdb7a5dbb1c27e6f07d405bee7313768f89f2a. The historical proposal is retained for provenance; this matrix supersedes its statuses. Observations on stock are not validation of the port. Do not infer X800K or V20 equivalence.
| Component | Stock observation | Evidence status | Port / remaining work |
|---|---|---|---|
| Model | LGM-X800L, anna, X800L20j, Android 8.0 | VERIFIED_ON_DEVICE | X800L first; X800K unverified |
| SoC/GPU | MSM8996 rev 3.1, SoC ID 246, Adreno 530, kernel 3.18.71-perf+ | VERIFIED_ON_DEVICE | DTS/driver port not exercised |
| Boot | green, enforcing, flash.locked=1; observed aliases and sizes in baseline | VERIFIED_ON_DEVICE (reported) | BLOCKED unlock/recovery; exact GPT/boot images unverified |
| Display | 1440x2720 at ~60 Hz, density 640, fb0/fb1 | VERIFIED_ON_DEVICE | panel mapping/crop, touch controller BLOCKED |
| ESS DAC | es9218-codec bound at I2C 6-0048 (address 0x48); stock SEC_MI2S_RX and normal/advanced/AUX mixer identifiers | VERIFIED_ON_DEVICE (binding/configuration) | physical wiring, actual transport/analog route and port unverified; do not hardcode bus number |
| Headset/DAC | h2w 0/2; hifi_mode 0/10/11, property OFF/OFF/ON for observed disconnected/connected-off/connected-on states | VERIFIED_ON_DEVICE (observed states) | actual impedance thresholds, AUX and high gain NOT_EXERCISED |
| Audio playback | 44.1k/16 source -> 48k PCM16 both DAC states; 96/192k packed PCM24 DIRECT with DAC ON | VERIFIED_ON_DEVICE (framework/HAL; 48k ALSA) | physical 96/192k PCM/codec clock BLOCKED; DAC-OFF hi-res, bit-perfect and analog output NOT_EXERCISED |
| Suspend/resume | short screen-off 96k DIRECT playback with audio wake-lock | VERIFIED_ON_DEVICE (snapshot) | deep suspend, long unplugged playback and endurance NOT_EXERCISED |
| PMIC/charging/thermal | battery service and thermal nodes readable | VERIFIED_ON_DEVICE | DT wiring and functional protections NOT_EXERCISED |
| Wi-Fi/Bluetooth | stock settings on/off respectively | VERIFIED_ON_DEVICE (settings) | chip and functional validation NOT_EXERCISED |
| Storage/USB | partition aliases and sizes, ADB/MTP enumeration; no distinct vendor alias observed | VERIFIED_ON_DEVICE | GPT, vendor layout and OTG not exercised; microSD BLOCKED |
| GPIO/regulator/I2C | class and bus enumeration; restricted debug access | VERIFIED_ON_DEVICE / BLOCKED | complete bindings unresolved |
| Android 15 app compatibility | stock Android 8.0 only | VERIFIED_ON_DEVICE (identity) | port NOT_EXERCISED |
Record model, firmware, source path/evidence ID, date, and confidence for further findings.
