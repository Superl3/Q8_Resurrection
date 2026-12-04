# B S2 update
Main 1a54bae998d152f131c1bc57de8a485bb8ba26a9; previous B 78f9bcbba40825b8248db4cae7cc15811b8ef48d; merge 4916229c5d1a3bbc35e2fd9b22c94311d3de0e58 (two parents, disjoint changes).
- STATIC_VERIFIED source inspection: S2 codec + runtime, upstream 4.4.302 SEC_MI2S fixed-name link, 3.18.71 and 3.18.109 community ANNA DTS variants; see docs/KERNEL_PORTING.md and historical-board-candidates.json. Historical values are not live X800L wiring.
- IMPLEMENTED_UNTESTED pending CI: patch 0002, phandle-only DTS include, audio config, DTB gate and 10 synthetic tests, build gate/CI. CI result must be independently checked; no kernel compile claimed.
- BLOCKED: exact X800L20j KDZ/selected stock DTB, GPL archive provenance, board/ESS revision, actual 96/192 kernel clock and electrical route, complete board DTS, anna build. Local 2026-12-04 attempt: git ls-remote ... lineage-22.2 failed Could not resolve host: github.com; arm64 GCC/dtc unavailable. No device access or flash.
- NOT_EXERCISED: physical port, suspend, impedance/AUX, 44.1 native.
- CI reference compile attempt configured with experimental Ubuntu toolchain; no release lock modified.
