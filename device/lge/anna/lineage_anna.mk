# SPDX-License-Identifier: Apache-2.0
$(call inherit-product, $(SRC_TARGET_DIR)/product/core_64_bit.mk)
$(call inherit-product, $(SRC_TARGET_DIR)/product/full_base.mk)
$(call inherit-product, vendor/lineage/config/common_mobile_full.mk)
$(call inherit-product, device/lge/anna/device.mk)

PRODUCT_NAME := lineage_anna
PRODUCT_DEVICE := anna
PRODUCT_BRAND := lge
PRODUCT_MODEL := LGM-X800L
PRODUCT_MANUFACTURER := LGE
