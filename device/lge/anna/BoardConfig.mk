# SPDX-License-Identifier: Apache-2.0
DEVICE_PATH := device/lge/anna

TARGET_ARCH := arm64
TARGET_ARCH_VARIANT := armv8-a
TARGET_CPU_ABI := arm64-v8a
TARGET_CPU_VARIANT := generic
TARGET_CPU_VARIANT_RUNTIME := kryo
TARGET_2ND_ARCH := arm
TARGET_2ND_ARCH_VARIANT := armv8-a
TARGET_2ND_CPU_ABI := armeabi-v7a
TARGET_2ND_CPU_VARIANT := generic
TARGET_2ND_CPU_VARIANT_RUNTIME := kryo
TARGET_BOARD_PLATFORM := msm8996

# Development consumes real source configuration, not approval records.
# W2/W4 supply board and audio inputs. Never substitute other-board values.
ifeq ($(TARGET_PRODUCT),lineage_anna_dev)
TARGET_KERNEL_SOURCE := kernel/lge/msm8996
# Actual resolved W2/W3 development config committed in kernel checkout.
TARGET_KERNEL_CONFIG ?= vendor/lge/anna_dap_defconfig
TARGET_NO_BOOTLOADER := true
TARGET_BOOTLOADER_BOARD_NAME := MSM8996
BOARD_USES_ALSA_AUDIO := true
BOARD_USES_QCOM_HARDWARE := true
# Pinned Lineage kernel toolchain (same Clang/GCC family as offline Kbuild).
TARGET_KERNEL_CLANG_PATH := $(abspath prebuilts/clang/kernel/linux-x86/clang-r416183b)
TARGET_KERNEL_CLANG_COMPILE := true
-include $(DEVICE_PATH)/config/board-development.mk
-include $(DEVICE_PATH)/config/audio-development.mk
include $(DEVICE_PATH)/audio/source-board.mk
else
# No V20 board/boot/partition/thermal defaults. A/B/D/M must supply
# reviewed evidence-backed settings; do not generate installable images yet.
ifeq ($(wildcard $(DEVICE_PATH)/config/board-verified.mk),)
$(error anna: BLOCKED - reviewed A/B/D/M board contract missing)
endif
ifeq ($(wildcard $(DEVICE_PATH)/config/product-verified.mk),)
$(error anna: BLOCKED - reviewed C/D/E/M product contract missing)
endif
include $(DEVICE_PATH)/config/board-verified.mk
ifeq ($(wildcard $(DEVICE_PATH)/config/audio-verified.mk),)
$(error anna: BLOCKED - reviewed C/D/M audio contract missing)
endif
include $(DEVICE_PATH)/config/audio-verified.mk
include $(DEVICE_PATH)/audio/board.mk

ANNA_REQUIRED_BOARD_VARS := BOARD_BOOTIMAGE_PARTITION_SIZE BOARD_RECOVERYIMAGE_PARTITION_SIZE BOARD_SYSTEMIMAGE_PARTITION_SIZE TARGET_KERNEL_SOURCE TARGET_KERNEL_CONFIG TARGET_RECOVERY_FSTAB DEVICE_MANIFEST_FILE
$(foreach v,$(ANNA_REQUIRED_BOARD_VARS),$(if $(strip $($(v))),,$(error anna: missing reviewed $(v))))
endif
ifneq ($(TARGET_BOARD_PLATFORM),msm8996)
$(error anna: invalid platform)
endif
ifneq ($(TARGET_ARCH),arm64)
$(error anna: invalid architecture)
endif
ifneq ($(TARGET_2ND_ARCH),arm)
$(error anna: invalid secondary architecture)
endif
ifeq ($(SELINUX_IGNORE_NEVERALLOWS),true)
$(error anna: neverallow bypass prohibited)
endif
ifneq ($(findstring androidboot.selinux=permissive,$(BOARD_KERNEL_CMDLINE)),)
$(error anna: permissive boot prohibited)
endif
SELINUX_IGNORE_NEVERALLOWS := false
TARGET_OTA_ASSERT_DEVICE := anna
PRODUCT_OTA_ENFORCE_VINTF_KERNEL_REQUIREMENTS := true
