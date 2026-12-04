# S2 — Stock audio evidence (partial)

Device LGM-X800L, X800L20j, anna. See [stock baseline](STOCK_BASELINE.md).
Capture 2026-12-04 14:38:43.970480Z to 14:38:49.500656Z, ordinary ADB shell UID 2000. User authorized audio state comparisons; no root, reboot, flashing or system writes.

## Live codec identification — VERIFIED_ON_DEVICE

- `cat /sys/bus/i2c/devices/6-0048/name` identifies `es9218-codec`.
- `readlink /sys/bus/i2c/devices/6-0048/driver` resolves to `../../../../../bus/i2c/drivers/es9218-codec`.
- Platform driver listing contains `msm8996-asoc-snd`, `tasha_codec`, `wcd-gpio-ctrl`, and `wcd9xxx_intc`.
- This establishes the live kernel's named I2C device and bound driver at bus 6 address 0x48, not electrical performance, complete DT wiring, or active audio routing. Bus numbers can change in a port.

## Disconnected reference

23 probes: 20 VERIFIED_ON_DEVICE, 3 BLOCKED.
Before and after: h2w=0, persist.audio.hifi_dac=OFF, hifi_mode=0.
No active PCM parameters; three standby mixer threads at 48000 Hz PCM16. Display awake. Baseline not a power benchmark.
Local archive `S2/20261204T143843970496Z-disconnected/s2-audio-evidence.zip`; SHA-256 `a53296c3003cbd17302aa1ec0d781913914d9fe561008a665d9cddc8d1f7cf28`. Member hashes and CRC verified.
Raw logs remain local.

## Test preparation and blockers

Three synthetic 45-second stereo WAV fixtures generated and headers validated: 44100 Hz PCM16, 96000 Hz PCM24, 192000 Hz PCM24. Peak signal <=0.04 full scale. Local files only; transfer aborted at device gate when ADB changed to offline. Windows USB MTP and ADB interfaces remain enumerated. One host ADB reconnect attempt did not recover transport.

Headphone insertion, DAC ON/OFF, actual playback, sample-rate routing, screen-off playback and impedance testing: NOT_EXERCISED. Need authorized ADB transport and physical headphones. Do not interpret source file sample rate as actual PCM/DAC rate, and do not infer high-impedance mode without runtime evidence.
