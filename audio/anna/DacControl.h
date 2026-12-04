/* Copyright (C) 2020 The LineageOS Project
 * SPDX-License-Identifier: Apache-2.0
 * anna adaptation of the upstream IDacControl service.
 */
#pragma once
#include <vendor/lge/hardware/audio/dac/control/2.0/IDacControl.h>
#include <android/hardware/audio/6.0/IDevicesFactory.h>
#include <android/hardware/audio/6.0/IDevice.h>

namespace vendor::lge::hardware::audio::dac::control::V2_0::implementation {
using ::android::hardware::Return;
using ::android::hardware::Void;

class DacControl final : public IDacControl {
public:
    Return<void> getSupportedFeatures(getSupportedFeatures_cb cb) override;
    Return<void> getSupportedFeatureValues(Feature, getSupportedFeatureValues_cb cb) override;
    Return<bool> getHifiDacState() override;
    Return<bool> setHifiDacState(bool enable) override;
    Return<bool> setFeatureValue(Feature, int32_t) override { return false; }
    Return<int32_t> getFeatureValue(Feature) override { return -1; }
    Return<int32_t> getCustomFilterShape() override { return -1; }
    Return<bool> setCustomFilterShape(int32_t) override { return false; }
    Return<int32_t> getCustomFilterSymmetry() override { return -1; }
    Return<bool> setCustomFilterSymmetry(int32_t) override { return false; }
    Return<int32_t> getCustomFilterCoeff(int32_t) override { return -1; }
    Return<bool> setCustomFilterCoeff(int32_t, int32_t) override { return false; }
    Return<bool> resetCustomFilterCoeffs() override { return false; }
private:
    bool connect();
    ::android::sp<::android::hardware::audio::V6_0::IDevice> primary_;
};
}
