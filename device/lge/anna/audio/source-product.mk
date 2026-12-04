# SPDX-License-Identifier: Apache-2.0
# Candidate packages taken from msm8996-common and v20-common lineage-22.2.
# Real source modules for compile-only and release products; no private copies.
# Service init RC and VINTF fragment come from hardware/lge's Android.bp.
PRODUCT_SOONG_NAMESPACES += device/lge/msm8996-common hardware/lge
PRODUCT_PACKAGES += \
    android.hardware.audio@2.0-impl \
    android.hardware.audio@6.0 \
    android.hardware.audio@6.0-impl \
    android.hardware.audio.common@6.0 \
    android.hardware.audio.common@6.0-util \
    android.hardware.audio.effect@2.0-impl \
    android.hardware.audio.effect@6.0 \
    android.hardware.audio.effect@6.0-impl \
    android.hardware.audio.service.lge_msm8996 \
    android.hardware.bluetooth.audio@2.1-impl \
    audio.bluetooth.default \
    audio.primary.msm8996 \
    audio.r_submix.default \
    audio.usb.default \
    libaudio-resampler \
    libaudioroute \
    libqcompostprocbundle \
    libqcomvisualizer \
    libqcomvoiceprocessing \
    libvolumelistener \
    audio_amplifier.lge \
    vendor.lge.hardware.audio.dac.control@2.0-service

# Not the proprietary Oreo HAL. D's initial service exposes preference only.
# No upstream panel, gain/filter UI, or feature-advertising property yet.
PRODUCT_VENDOR_PROPERTIES += ro.hardware.audio_amplifier=lge

