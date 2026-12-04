# Project scope
Owner: M. Initial target: LineageOS 22.2 / Android 15, LG Q8 2017 X800K/L (anna). Target is provisional pending source and hardware verification.
Required: main display/touch, ESS DAC and 3.5mm output, impedance detection and amplifier control, Wi-Fi/Bluetooth, charging and thermal protection, microSD/USB/OTG, suspend/resume, screen-off playback and modern app compatibility.
Priority: stability, responsiveness, playback quality, power efficiency. Reuse verified V20/MSM8996 code at source level; no cross-model binary flashing. Exclude second-screen UI; retain panel initialization as necessary. Camera, VoLTE, NFC, GPS, DMB and fingerprint are deferred. Preserve stock thermal protections. No dummy DAC implementation or permissive SELinux as final solution.
Release gate: approved recovery/install path, reproducible build, actual device boot and verified DAC operation.
