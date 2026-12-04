# B hardware matrix proposal (not shared matrix)
Evidence: main 1a54bae998d152f131c1bc57de8a485bb8ba26a9, STOCK_AUDIO_S2.md and STOCK_AUDIO_S2_RUNTIME.md; X800L20j only. Historical source candidates are not stock-verified.
| Area | Observed / upstream lead | Port status and blocker |
|---|---|---|
| SoC/GPU | MSM8996 rev 3.1 ID 246 / Adreno 530 | BLOCKED: board-level DT and boot validation |
| Main LCD/secondary | 1440x2720 service output, two fb nodes; V20 ELSA disable option | BLOCKED: panel ID, timings, crop and DSI sequence |
| Touch/backlight | V20 LG4945/SW49407, LM3697 candidates | BLOCKED: Q8 identification, GPIO/IRQ/backlight |
| GPIO/regulator/PMIC | generic MTP model, bus/class enumeration | BLOCKED: exact nodes, voltages, polarity, power order |
| Battery/charging/thermal | stock services readable | BLOCKED: fuel gauge, battery profile, protection |
| ESS | stock es9218-codec bound at 0x48; SEC_MI2S_RX; historical rev0 SD0 vs revA/B/1.0 SD1 | BLOCKED: selected stock DTB, chip/board revision, physical pins/clocks; phandle machine patch implemented |
| Wi-Fi/BT | stock settings only; V20 bcmdhd | BLOCKED: chip IDs, firmware, power |
| UFS/microSD/USB | boot aliases, MTP/ADB observation | BLOCKED: controller DT and OTG |
| Suspend/audio wake | short screen-off 96k DIRECT and audio wakelock | BLOCKED: physical clock, deep suspend and endurance |
| X800K | not sampled | BLOCKED: variant-specific evidence |
Do not downgrade verified stock observations; functional port verification is separate.
