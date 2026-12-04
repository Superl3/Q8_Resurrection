# SPDX-License-Identifier: Apache-2.0
# Source-based MSM8996 audio; reviewed D contract must be supplied first.
AUDIO_FEATURE_ENABLED_EXT_AMPLIFIER := true
AUDIO_FEATURE_ENABLED_EXTN_FORMATS := true
AUDIO_FEATURE_ENABLED_PCM_OFFLOAD := true
AUDIO_FEATURE_ENABLED_PCM_OFFLOAD_24 := true
BOARD_USES_ALSA_AUDIO := true
BOARD_LGE_HAS_HIFI_QUAD_DAC := true

# D owns real plugin/mixer and the runtime exclusive-headphone/media guard.
# Explicitly activate only the reviewed D source port, not the stock service.
ifneq ($(ANNA_BUILD_LANE),development)
ifneq ($(ANNA_DAC_BRINGUP),true)
$(error anna audio: reviewed D bring-up flag required)
endif
endif
ANNA_AUDIO_VERIFIED_DIR := device/lge/anna/audio/verified
ifneq ($(ANNA_DAC_PLUGIN_INCLUDE_DIR),$(ANNA_AUDIO_VERIFIED_DIR))
$(error anna audio: use D reviewed directory for the generated plugin)
endif
ifeq ($(strip $(ANNA_DAC_PLUGIN_INCLUDE_DIR)),)
$(error anna audio: missing reviewed D DAC plugin include directory)
endif
ifeq ($(wildcard $(ANNA_DAC_PLUGIN_INCLUDE_DIR)/dac_plugin.h),)
$(error anna audio: missing reviewed dac_plugin.h)
endif
TARGET_DAC_PLUGIN_INCLUDE_DIR := $(ANNA_DAC_PLUGIN_INCLUDE_DIR)

# D/M approve this include after checking real kernel sysfs and least privilege.
ifeq ($(strip $(ANNA_DAC_SEPOLICY_MK)),)
$(error anna audio: missing reviewed DAC SELinux integration)
endif
ifeq ($(wildcard $(ANNA_DAC_SEPOLICY_MK)),)
$(error anna audio: reviewed DAC SELinux makefile not found)
endif
include $(ANNA_DAC_SEPOLICY_MK)
BOARD_VENDOR_SEPOLICY_DIRS += device/lge/anna/sepolicy/dac_guard

ANNA_AUDIO_CONFIGS := dac_plugin.h audio_policy_configuration.xml audio_platform_info.xml mixer_paths_tasha.xml audio_effects.xml audio_output_policy.conf audio_tuning_mixer.txt listen_platform_info.xml
ifneq ($(ANNA_BUILD_LANE),development)
ANNA_AUDIO_CONFIGS += review.json
endif
$(foreach f,$(ANNA_AUDIO_CONFIGS),$(if $(wildcard $(ANNA_AUDIO_VERIFIED_DIR)/$(f)),,$(error anna audio: missing reviewed $(f))))

# Release requires the exact reviewed policy. Development may compile a real candidate.
ifneq ($(ANNA_BUILD_LANE),development)
ifneq ($(shell cmp -s device/lge/anna/audio/audio_policy_configuration.xml $(ANNA_AUDIO_VERIFIED_DIR)/audio_policy_configuration.xml && echo match),match)
$(error anna audio: reviewed policy differs from tracked C candidate)
endif

endif
