/* SPDX-License-Identifier: Apache-2.0
 * Included inside SUPPORT_HIFI_QUAD_DAC in pinned LGE amplifier.c.
 * Called under the CAF audio-device lock. No direct sysfs/register writes.
 */
static const char *const anna_request = "vendor.audio.anna.dac.requested";
static const char *const anna_ready = "vendor.audio.anna.dac.ready";

static int lge_amplifier_set_output_devices(struct amplifier_device *device, uint32_t devices)
{
    lge_amplifier_device_t *amp = (lge_amplifier_device_t *)device;
    if (!amp || !amp->adev) return -EINVAL;
    struct audio_device *adev = amp->adev;
    if (devices != SND_DEVICE_OUT_HEADPHONES) return 0;
    if (adev->snd_dev_ref_cnt[SND_DEVICE_OUT_HEADPHONES] > 0) return 0;

    bool exclusive = true;
    for (int i = SND_DEVICE_OUT_BEGIN; i < SND_DEVICE_OUT_END; ++i)
        if (adev->snd_dev_ref_cnt[i] > 0) exclusive = false;
    bool ess = anna_dac_select(property_get_bool(anna_request, false),
                               exclusive, adev->mode == AUDIO_MODE_NORMAL,
                               ANNA_DAC_CONFIG_REVIEWED == 1 && property_get_bool(anna_ready, false));
    int rc = platform_set_snd_device_backend(SND_DEVICE_OUT_HEADPHONES,
                    ess ? HIFI_DAC_BACKEND : DEFAULT_BACKEND,
                    ess ? HIFI_DAC_INTERFACE : DEFAULT_INTERFACE);
    if (rc < 0) return rc;
    adev->anna_ess_selected = ess;
    ALOGI("anna DAC: selected=%s (not physical readback)", ess ? "ess" : "bypass");
    return 0;
}

static int anna_enable_output_devices(struct amplifier_device *device,
                                     uint32_t devices, bool enable)
{
    lge_amplifier_device_t *amp = (lge_amplifier_device_t *)device;
    if (!amp || !amp->adev) return -EINVAL;
    if (devices != SND_DEVICE_OUT_HEADPHONES || enable) return 0;
    /* CAF calls this after resetting the selected path at the last reference. */
    int rc = platform_set_snd_device_backend(SND_DEVICE_OUT_HEADPHONES,
                                            DEFAULT_BACKEND, DEFAULT_INTERFACE);
    amp->adev->anna_ess_selected = false;
    return rc;
}

static int lge_amplifier_set_parameters(struct amplifier_device *device,
                                       struct str_parms *parms)
{
    lge_amplifier_device_t *amp = (lge_amplifier_device_t *)device;
    if (!amp || !amp->adev || !parms) return -EINVAL;
    char value[8] = {0};
    int len = str_parms_get_str(parms, "hifi_dac", value, sizeof(value));
    if (len < 0) return 0;
    if ((size_t)len >= sizeof(value)) return -EINVAL;
    if (!property_get_bool(anna_ready, false)) return -ENODEV;

    bool current = property_get_bool(anna_request, false), next;
    int rc = anna_dac_preference(value, !list_empty(&amp->adev->usecase_list),
                                 current, &next);
    if (rc < 0 || current == next) return rc;
    if (property_set(anna_request, next ? "true" : "false") != 0) return -EIO;
    return 0;
}
