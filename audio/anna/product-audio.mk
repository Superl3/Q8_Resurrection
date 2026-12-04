# SPDX-License-Identifier: Apache-2.0
# Include from C's config/product-verified.mk. Never include v20.mk wholesale.
ifeq ($(ANNA_DAC_BRINGUP),true)
ANNA_AUDIO_VERIFIED := device/lge/anna/audio/verified
ANNA_AUDIO_FILES := mixer_paths_tasha.xml audio_platform_info.xml audio_policy_configuration.xml
$(foreach f,$(ANNA_AUDIO_FILES),$(if $(wildcard $(ANNA_AUDIO_VERIFIED)/$(f)),,$(error anna DAC: missing reviewed $(f))))
PRODUCT_PACKAGES += audio.primary.msm8996 audio_amplifier.lge \
    vendor.lge.hardware.audio.dac.control@2.0-service
PRODUCT_VENDOR_PROPERTIES += ro.hardware.audio_amplifier=lge
PRODUCT_COPY_FILES += $(foreach f,$(ANNA_AUDIO_FILES),$(ANNA_AUDIO_VERIFIED)/$(f):$(TARGET_COPY_OUT_VENDOR)/etc/$(f))
# C selects the audio@6.0 service, effects and policy includes separately.
# No QuadDACPanel, gain settings, extra daemon or persist property restoration.
endif
