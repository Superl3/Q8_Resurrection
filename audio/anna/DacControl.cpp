/* Copyright (C) 2020 The LineageOS Project
 * SPDX-License-Identifier: Apache-2.0
 * anna: only the reviewed on/off preference is exposed during bring-up.
 */
#include "DacControl.h"
#include <cutils/properties.h>
#include <android-base/logging.h>

namespace vendor::lge::hardware::audio::dac::control::V2_0::implementation {
namespace audio6 = ::android::hardware::audio::V6_0;
using ::android::hardware::hidl_vec;

static constexpr char kReady[] = "vendor.audio.anna.dac.ready";
static constexpr char kRequest[] = "vendor.audio.anna.dac.requested";

bool DacControl::connect() {
    if (!property_get_bool(kReady, false)) return false;
    if (primary_ != nullptr) return true;
    auto factory = audio6::IDevicesFactory::tryGetService();
    if (factory == nullptr) return false;
    auto ret = factory->openDevice("primary", [this](audio6::Result status,
            const ::android::sp<audio6::IDevice>& device) {
        if (status == audio6::Result::OK) primary_ = device;
    });
    if (!ret.isOk()) primary_.clear();
    return primary_ != nullptr;
}

Return<void> DacControl::getSupportedFeatures(getSupportedFeatures_cb cb) {
    hidl_vec<Feature> features;
    if (connect()) {
        features.resize(1);
        features[0] = Feature::QuadDAC;
    }
    cb(features);
    return Void();
}

Return<void> DacControl::getSupportedFeatureValues(Feature, getSupportedFeatureValues_cb cb) {
    cb(FeatureStates{});
    return Void();
}

Return<bool> DacControl::getHifiDacState() {
    // HIDL legacy bool is a preference, not an active physical route.
    return connect() && property_get_bool(kRequest, false);
}

Return<bool> DacControl::setHifiDacState(bool enable) {
    if (!connect()) return false;
    hidl_vec<audio6::ParameterValue> values;
    values.resize(1);
    values[0].key = "hifi_dac";
    values[0].value = enable ? "on" : "off";
    auto ret = primary_->setParameters({}, values);
    if (!ret.isOk()) {
        primary_.clear();
        return false;
    }
    if (static_cast<audio6::Result>(ret) != audio6::Result::OK) return false;
    // HAL must acknowledge the exact requested preference.
    return property_get_bool(kRequest, false) == enable &&
           property_get_bool(kReady, false);
}
}
