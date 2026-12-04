# SPDX-License-Identifier: Apache-2.0
# Proposed reuse entry point for patched, reviewed hardware/lge policy.
# Do not select this from config/audio-verified.mk until D/M finish the
# sysfs-label, optional feature and neverallow review described in audio/README.md.
ifneq ($(SEPOLICY_PATH),device/qcom/sepolicy-legacy-um)
$(error anna DAC: review requires the MSM8996 legacy-um sepolicy layout)
endif
ifeq ($(filter hardware/lge/sepolicy/vendor,$(BOARD_VENDOR_SEPOLICY_DIRS)),)
include hardware/lge/sepolicy/SEPolicy.mk
endif
ifeq ($(filter hardware/lge/sepolicy/vendor/legacy-um,$(BOARD_VENDOR_SEPOLICY_DIRS)),)
$(error anna DAC: missing legacy-um DAC policy integration)
endif
ifeq ($(filter hardware/lge/sepolicy/public,$(SYSTEM_EXT_PUBLIC_SEPOLICY_DIRS)),)
$(error anna DAC: missing public HAL type definitions)
endif
ifeq ($(filter hardware/lge/sepolicy/private,$(SYSTEM_EXT_PRIVATE_SEPOLICY_DIRS)),)
$(error anna DAC: missing private DAC panel policy)
endif
