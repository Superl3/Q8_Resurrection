# Source lock — development reference
Owner: M/E. M1 decision: adopt the exact 12 upstream reference SHAs in [candidate inventory](../manifests/upstream-candidates.json) for integration and offline component work. M previously verified 12/12 branch heads; B/C/D/E agreed on kernel/common/HAL pins. This is **not an approved full build profile**. Do not resolve moving branch heads during a reproducible attempt. The manifest snapshot contains transitive floating refs; flatten and review before a full build. License review, proprietary ABI, compiler selection, integrated source commits and full manifest remain BLOCKED.

| Source | Branch | Immutable commit |
|---|---|---|
| [manifest](https://github.com/LineageOS/android) | lineage-22.2 | `05181905a9103bc867995b7fe95cac624ce7ec11` |
| [v20-common](https://github.com/LineageOS/android_device_lge_v20-common) | lineage-22.2 | `587a3fe64b091fea2040a9611563c997daf8726f` |
| [msm8996-common](https://github.com/LineageOS/android_device_lge_msm8996-common) | lineage-22.2 | `45e3845fa4a663ee2ad9548fc590876a864ed3df` |
| [kernel](https://github.com/LineageOS/android_kernel_lge_msm8996) | lineage-22.2 | `d06f8fdaba1f951e917c71965605dd3fd4dc8734` |
| [caf-audio](https://github.com/LineageOS/android_hardware_qcom_audio) | lineage-22.2-caf-msm8996 | `560c079979144611f90e32f5a7485e631ef022c9` |
| [lge-hardware](https://github.com/LineageOS/android_hardware_lge) | lineage-22.2 | `9f89fe0e8b193ae8b8fce99e56bb3f53ab012696` |
| [timekeep](https://github.com/LineageOS/android_hardware_sony_timekeep) | lineage-22.2 | `5344c87a1e21dc09a70dd9ac5ce6f020003c0f43` |
| [caf-display](https://github.com/LineageOS/android_hardware_qcom_display) | lineage-22.2-caf-msm8996 | `92dc6b713dc4b4d37959b6af1078b98dd73ba740` |
| [caf-media](https://github.com/LineageOS/android_hardware_qcom_media) | lineage-22.2-caf-msm8996 | `cff2d89174901b16d404df2461e76cc8c9b24d8c` |
| [gcc-arm64](https://github.com/LineageOS/android_prebuilts_gcc_linux-x86_aarch64_aarch64-linux-android-4.9) | lineage-19.1 | `5e030eafe024784a73cdf47e6936ac0dbfc763dc` |
| [gcc-arm](https://github.com/LineageOS/android_prebuilts_gcc_linux-x86_arm_arm-linux-androideabi-4.9) | lineage-19.1 | `111258a10e017f067b27e6cfcea7619d753f3309` |
| [clang-kernel](https://github.com/LineageOS/android_prebuilts_clang_kernel_linux-x86_clang-r416183b) | lineage-20.0 | `54220fd601050b350b2af7adc913089ebf0e7aed` |

Stock: X800L10h SHA-256 `d395e95028df9dd01216e7b64544a6b86fd7edb0d38e4a6a2204801911e0a4b1` (S3 static evidence, catalog MD5 match, OEM trust unverified); X800L20j S1/S2 runtime reference; X800L20a S4 SHA-256 `ccbc51bd8a3db3b7b2b0df2f0dc212255417e976b09c1c29cdaba80c3075314d` is the primary static firmware reference; X800L20j remains the live runtime baseline. S4 evidence commit `d616da3c13a13869284ed7a3af180e4ad5aa28ac`. See [S4 handoff](../reports/firmware/S4-HANDOFF.md). See [S3 handoff](../reports/firmware/S3-HANDOFF.md). License and dependency evidence: [E proposal](SOURCE_LOCK.proposal.md), not blanket redistribution approval. Do not create APPROVED build-profile.json or resolved.xml before actual input and review requirements are fulfilled.
