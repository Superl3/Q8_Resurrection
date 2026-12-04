# SPDX-License-Identifier: Apache-2.0
LOCAL_PATH := device/lge/anna

# Stock density; panel geometry and cutout mapping remain B's responsibility.
PRODUCT_AAPT_CONFIG := normal
PRODUCT_AAPT_PREF_CONFIG := xxxhdpi
PRODUCT_VENDOR_PROPERTIES += ro.sf.lcd_density=640
$(call inherit-product, frameworks/native/build/phone-xhdpi-4096-dalvik-heap.mk)
PRODUCT_SYSTEM_SERVER_COMPILER_FILTER := speed-profile

# Do not inherit msm8996.mk or v20.mk wholesale: they install other-board
# calibration, manifests, camera/radio/NFC/GNSS, and V20 display/thermal files.
# M/E will review this file's source-specific package and namespace selections.
# BoardConfig rejects builds unless both approved contract files exist.
ifeq ($(ANNA_BUILD_LANE),development)
$(call inherit-product-if-exists, device/lge/anna/config/product-development.mk)
else
$(call inherit-product-if-exists, device/lge/anna/config/product-verified.mk)
endif

# Do not activate the candidate until D/M provide the reviewed runtime contract.
ifeq ($(ANNA_BUILD_LANE),development)
ifneq ($(wildcard device/lge/anna/config/audio-development.mk),)
$(call inherit-product, device/lge/anna/audio/product.mk)
endif
else
ifneq ($(wildcard device/lge/anna/config/audio-verified.mk),)
$(call inherit-product, device/lge/anna/audio/product.mk)
endif

endif
