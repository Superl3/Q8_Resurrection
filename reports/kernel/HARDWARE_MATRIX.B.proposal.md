# B hardware matrix proposal (not shared matrix)
Evidence S commit 585965cb8f5688ef709c449137b2fd3da99b92e7; X800L20j only.
| Area | Observed / upstream lead | Port status and blocker |
|---|---|---|
| SoC/GPU | MSM8996 rev 3.1 ID 246 / Adreno 530 | BLOCKED: board-level DT and boot validation |
| Main LCD/secondary | 1440x2720 service output, two fb nodes; V20 ELSA disable option | BLOCKED: panel ID, timings, crop and DSI sequence |
| Touch/backlight | V20 LG4945/SW49407, LM3697 candidates | BLOCKED: Q8 identification, GPIO/IRQ/backlight |
| GPIO/regulator/PMIC | generic MTP model, bus/class enumeration | BLOCKED: exact nodes, voltages, polarity, power order |
| Battery/charging/thermal | stock services readable | BLOCKED: fuel gauge, battery profile, protection |
| ESS | stock Es9218 and SEC_MI2S_RX, upstream es9218.c closer names | BLOCKED: binding, pins, clocks, machine route and D validation |
| Wi-Fi/BT | stock settings only; V20 bcmdhd | BLOCKED: chip IDs, firmware, power |
| UFS/microSD/USB | boot aliases, MTP/ADB observation | BLOCKED: controller DT and OTG |
| Suspend/audio wake | no controlled baseline | BLOCKED: wake IRQ, PM, screen-off playback |
| X800K | not sampled | BLOCKED: variant-specific evidence |
Do not downgrade verified stock observations; functional port verification is separate.
