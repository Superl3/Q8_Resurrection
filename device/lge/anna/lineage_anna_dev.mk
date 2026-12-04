# SPDX-License-Identifier: Apache-2.0
# Compile-only product. Never a release or installation candidate.
$(call inherit-product, device/lge/anna/lineage_anna.mk)
PRODUCT_NAME := lineage_anna_dev
PRODUCT_DEVICE := anna
