# SELinux
BLOCKED: no verified Q8 device-specific labels or allow rules. Start with enforcing policy; inspect source and AVC evidence after boot, grant narrow access to real DAC HAL domain and verified ALSA/sysfs nodes. Never use permissive, broad allow, or ignore neverallow. msm8996-common currently sets SELINUX_IGNORE_NEVERALLOWS := true; its policy must be audited and corrected before use. No empty or fake runtime domain is declared.

S2 update: live es9218-codec binding at I2C address 0x48; bus 6 is observational. The proposed gated policy import is audio/sepolicy.mk. It reuses actual upstream HAL/binder and panel types rather than inventing new ones. D/B must verify stable sysfs labels and prune unsupported writes before choosing it. See audio/README.md and C-003.
