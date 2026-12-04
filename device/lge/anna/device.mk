# SPDX-License-Identifier: Apache-2.0
LOCAL_PATH := device/lge/anna
PRODUCT_AAPT_CONFIG := normal
PRODUCT_AAPT_PREF_CONFIG := xxxhdpi
PRODUCT_VENDOR_PROPERTIES += ro.sf.lcd_density=640
$(call inherit-product, frameworks/native/build/phone-xhdpi-4096-dalvik-heap.mk)
PRODUCT_SYSTEM_SERVER_COMPILER_FILTER := speed-profile

# Development can compile the source modules without the runtime/private copy
# contract. W5's real product-development.mk adds board-specific runtime data
# and may inherit audio/product.mk once the actual private files are staged.
ifeq ($(TARGET_PRODUCT),lineage_anna_dev)
$(call inherit-product, device/lge/anna/audio/source-product.mk)
$(call inherit-product-if-exists, device/lge/anna/config/product-development.mk)
else
$(call inherit-product-if-exists, device/lge/anna/config/product-verified.mk)
ifneq ($(wildcard device/lge/anna/config/audio-verified.mk),)
$(call inherit-product, device/lge/anna/audio/product.mk)
endif
endif
