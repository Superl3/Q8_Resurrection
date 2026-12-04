# Hardware matrix proposal — X800L20j / anna

Evidence: [STOCK_BASELINE.md](STOCK_BASELINE.md). Status applies only to the stated observation; functionality is separately tracked. Do not infer X800K or V20 equivalence.

| Component | Stock observation | Evidence status | Functional validation |
|---|---|---|---|
| SoC/GPU | MSM8996 rev 3.1 / Adreno 530 | VERIFIED_ON_DEVICE | NOT_EXERCISED on port |
| Boot | green, enforcing, flash.locked=1 | VERIFIED_ON_DEVICE (reported properties) | BLOCKED: unlock/recovery not established |
| Display | 1440x2720 at ~60 Hz, two fb nodes | VERIFIED_ON_DEVICE | NOT_EXERCISED: main-panel mapping/crop |
| Touch | input proc access denied | BLOCKED | NOT_EXERCISED |
| DAC | Es9218 mixer identifiers, SEC_MI2S_RX, normal/advanced/AUX routes | VERIFIED_ON_DEVICE (configuration) | NOT_EXERCISED: actual DAC operation |
| Impedance | advanced and AUX route names | VERIFIED_ON_DEVICE (configuration) | NOT_EXERCISED: thresholds/gain |
| Wi-Fi/BT | Wi-Fi setting on, BT off | VERIFIED_ON_DEVICE (settings only) | NOT_EXERCISED |
| USB | MTP/ADB enumeration | VERIFIED_ON_DEVICE | OTG NOT_EXERCISED |
| microSD | no usable MMC result | BLOCKED | NOT_EXERCISED |
| Battery/thermal | battery service and thermal nodes readable | VERIFIED_ON_DEVICE | endurance/protection NOT_EXERCISED |
| GPIO/regulator/I2C | class/bus enumeration; debug access denied | VERIFIED_ON_DEVICE / BLOCKED | bindings NOT_EXERCISED |
| Suspend/resume | no controlled test | NOT_EXERCISED | NOT_EXERCISED |
| Music playback | standby mixer 48kHz PCM16, DAC off | VERIFIED_ON_DEVICE (snapshot) | NOT_EXERCISED |
| Android 15 apps | stock Android 8.0 | VERIFIED_ON_DEVICE | NOT_EXERCISED on port |

Merge this proposal into the shared hardware matrix only after coordination with other sessions. No port or kernel changes.
