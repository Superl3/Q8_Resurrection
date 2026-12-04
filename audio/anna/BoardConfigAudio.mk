# SPDX-License-Identifier: Apache-2.0
# Include from C's reviewed config/board-verified.mk, only after M approval.
ifeq ($(ANNA_DAC_BRINGUP),true)
ANNA_AUDIO_VERIFIED := device/lge/anna/audio/verified
ifeq ($(wildcard $(ANNA_AUDIO_VERIFIED)/dac_plugin.h),)
$(error anna DAC: missing local reviewed generated route header)
endif
ifeq ($(wildcard $(ANNA_AUDIO_VERIFIED)/review.json),)
$(error anna DAC: missing local review manifest)
endif
AUDIO_FEATURE_ENABLED_EXT_AMPLIFIER := true
BOARD_LGE_HAS_HIFI_QUAD_DAC := true
TARGET_DAC_PLUGIN_INCLUDE_DIR := $(ANNA_AUDIO_VERIFIED)
endif
