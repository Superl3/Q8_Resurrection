# Test matrix
Owner: E/T. Status vocabulary: VERIFIED_ON_DEVICE, BUILD_VERIFIED, STATIC_VERIFIED, IMPLEMENTED_UNTESTED, BLOCKED, NOT_EXERCISED. Evidence required for each verified result. Failed/blocked checks must preserve failure detail.
## Stock regression reference (X800L20j)
See [baseline](STOCK_BASELINE.md), [S2 codec](STOCK_AUDIO_S2.md), [S2 runtime](STOCK_AUDIO_S2_RUNTIME.md).
- STOCK-AUDIO-01: live es9218-codec binding at I2C address 0x48 and observed ordinary headset/DAC state transitions: VERIFIED_ON_DEVICE.
- STOCK-AUDIO-02: 44.1k/16 source -> 48k PCM16 both DAC states, confirmed at ALSA; 96/192k PCM24 DIRECT on DAC ON confirmed at framework/HAL: VERIFIED_ON_DEVICE. Physical direct PCM/DAC clock BLOCKED.
- STOCK-AUDIO-03: short screen-off 96k DIRECT activity: VERIFIED_ON_DEVICE (snapshot only). Deep suspend and unplugged endurance NOT_EXERCISED.
- STOCK-AUDIO-04: high impedance, AUX, DAC-OFF 96/192, bit-perfect/analog output: NOT_EXERCISED.
## Port acceptance
| ID | Acceptance criterion | Status |
|---|---|---|
| BOOT-01 | approved image boots to Android and ADB | BLOCKED |
| DISP-01 | main display and touch function | NOT_EXERCISED |
| PWR-01 | charging and temperature protection function | NOT_EXERCISED |
| AUDIO-01 | actual ESS route established, not UI flag alone; headset and safe toggle | NOT_EXERCISED |
| AUDIO-02 | safe impedance detection and gain transitions | NOT_EXERCISED |
| AUDIO-03 | 44.1/48/96/192 kHz tested individually; distinguish framework/HAL, ALSA and physical clock; 44.1k native is improvement target | NOT_EXERCISED |
| AUDIO-04 | screen-off playback and suspend/resume without interruptions, long unplugged endurance | NOT_EXERCISED |
| NET-01 | Wi-Fi and Bluetooth functional | NOT_EXERCISED |
| IO-01 | microSD and USB/OTG functional | NOT_EXERCISED |
| PERF-01 | comparable stock/ROM latency, power, heat measurements | NOT_EXERCISED |
| BUILD-01 | pinned manifest, clean build and artifact hash | BLOCKED |
Attach model/build, commit, artifact hash, method, expected/observed results, timestamp and sanitized evidence. Audio logs alone cannot prove analog performance.
