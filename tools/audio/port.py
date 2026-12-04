#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Transform exact pinned upstream sources in isolated anna forks, not V20.
Default --check is non-mutating and needs no proprietary files.
--apply requires local reviewed Q8 XML/route contract; never contacts a device.
"""
import argparse
from pathlib import Path
import subprocess
import sys
import json
from audit import make_header

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "audio/anna"
PINS = {"lge": "9f89fe0e8b193ae8b8fce99e56bb3f53ab012696",
        "qcom": "560c079979144611f90e32f5a7485e631ef022c9"}
DAC = "interfaces/hardware/audio/dac/control/2.0/default/"


def git(tree, *args):
    return subprocess.check_output(["git", "-C", str(tree), *args], text=True).strip()


def replace(text, old, new):
    if text.count(old) != 1:
        raise ValueError("expected one exact anchor: " + old[:100])
    return text.replace(old, new, 1)


def between(text, start, end, new):
    if text.count(start) != 1:
        raise ValueError("missing/nonunique start: " + start)
    i = text.index(start)
    j = text.index(end, i)
    return text[:i] + new + text[j:]


def read(tree, path):
    return (tree / path).read_text()


def plan(lge, qcom):
    l, q = {}, {}
    p = "amplifier/amplifier.c"
    s = read(lge, p)
    s = replace(s, '#include "dac_plugin.h"', '#include "dac_plugin.h"\n#include "route_policy.h"')
    s = between(s, "static int lge_amplifier_set_output_devices(",
                "#endif  // SUPPORT_HIFI_QUAD_DAC",
                (SRC / "amplifier_adapter.inc").read_text() + "\n")
    s = replace(s, "    lge_amplifier->adev = adev;\n    return 0;",
                """    lge_amplifier->adev = adev;
#ifdef SUPPORT_HIFI_QUAD_DAC
    /* Start in bypass on every HAL initialization. */
    if (property_set(anna_ready, "false") != 0 ||
        property_set(anna_request, "false") != 0 ||
        property_set(anna_ready, "true") != 0) return -EIO;
#endif
    return 0;""")
    s = replace(s, "    if (device) free(device);",
                """#ifdef SUPPORT_HIFI_QUAD_DAC
    if (property_set(anna_ready, "false") != 0)
        ALOGE("anna DAC: failed to clear ready");
#endif
    if (device) free(device);""")
    s = replace(s, "    lge_amplifier->amp_dev.set_output_devices = lge_amplifier_set_output_devices;",
                """    lge_amplifier->amp_dev.set_output_devices = lge_amplifier_set_output_devices;
    lge_amplifier->amp_dev.enable_output_devices = anna_enable_output_devices;""")
    l[p] = s
    l["amplifier/route_policy.h"] = (SRC / "route_policy.h").read_text()
    for name in ("DacControl.h", "DacControl.cpp"):
        l[DAC + name] = (SRC / name).read_text()
    p = DAC + "vendor.lge.hardware.audio.dac.control@2.0-service.rc"
    s = read(lge, p)
    l[p] = between(s, "on init\n", "on property:sys.boot_completed=1",
                   "# anna: no raw sysfs permission changes.\n")
    # Reuse the upstream public DAC domain and hwservice declarations.
    # Narrow the actual vendor policy in the isolated LGE fork; do not
    # import a duplicate policy directory or grant raw sysfs writes.
    policy = SRC / "sepolicy"
    for name in ("property.te", "property_contexts", "hal_audio_default.te"):
        p = "sepolicy/vendor/" + name
        l[p] = read(lge, p).rstrip() + "\n\n" + (policy / name).read_text()
    p = "sepolicy/vendor/hal_dac_control_default.te"
    existing = read(lge, p)
    if "sysfs_dac:file" not in existing:
        raise ValueError("unexpected LGE DAC service policy")
    l[p] = (policy / "hal_dac_control_default.te").read_text()
    p = "sepolicy/vendor/file_contexts"
    existing = read(lge, p)
    lines = existing.splitlines()
    if sum("u:object_r:sysfs_dac:s0" in line for line in lines) != 4:
        raise ValueError("unexpected upstream DAC file labels")
    l[p] = "\n".join(line for line in lines if
                     "u:object_r:sysfs_dac:s0" not in line) + "\n"
    p = "hal/audio_hw.h"
    q[p] = replace(read(qcom, p), "    bool native_playback_enabled;",
        "    bool native_playback_enabled;\n    bool anna_ess_selected; /* route choice, not readback */")
    p = "hal/audio_hw.c"
    s = read(qcom, p)
    # Include the exact same reviewed contract as LGE amplifier.
    s = replace(s, '#include "audio_hw.h"', '#include "audio_hw.h"\n#include "anna_dac_config.h"')
    lookup = """    if (platform_get_snd_device_name_extn(adev->platform, snd_device, device_name) < 0 ) {
        ALOGE("%s: Invalid sound device returned", __func__);
        return -EINVAL;
    }
"""
    route_lookup = """
    if (snd_device == SND_DEVICE_OUT_HEADPHONES) {
        strlcpy(device_name, adev->anna_ess_selected ? ESS_HIFI_MODE_MIXER_PATH :
                ESS_BYPASS_MODE_MIXER_PATH, sizeof(device_name));
    }
"""
    for anchor in (lookup, lookup.replace("< 0 )", "< 0)")):
        s = replace(s, anchor, anchor + route_lookup)
    s = replace(s, "    amplifier_set_output_devices(out_snd_device);",
        """    status = amplifier_set_output_devices(out_snd_device);
    if (status < 0) {
        usecase->out_snd_device = SND_DEVICE_NONE;
        usecase->in_snd_device = SND_DEVICE_NONE;
        return status;
    }""")
    s = replace(s, """        enable_snd_device(adev, out_snd_device);
    }

    if (in_snd_device != SND_DEVICE_NONE)""",
        """        int route_status = enable_snd_device(adev, out_snd_device);
        if (route_status < 0 && out_snd_device == SND_DEVICE_OUT_HEADPHONES) {
            usecase->out_snd_device = SND_DEVICE_NONE;
            usecase->in_snd_device = SND_DEVICE_NONE;
            return route_status;
        }
    }

    if (in_snd_device != SND_DEVICE_NONE)""")
    # Use one complete reviewed path, not two competing mixer paths.
    s = replace(s, """        amplifier_enable_devices(snd_device, true);
        audio_route_apply_and_update_path(adev->audio_route, device_name);""",
        """        amplifier_enable_devices(snd_device, true);
        int anna_route_rc = audio_route_apply_and_update_path(adev->audio_route, device_name);
        if (anna_route_rc < 0 && snd_device == SND_DEVICE_OUT_HEADPHONES &&
            adev->anna_ess_selected) {
            ALOGE("anna DAC: ESS path application failed (%d)", anna_route_rc);
            audio_route_reset_and_update_path(adev->audio_route, device_name);
            amplifier_enable_devices(snd_device, false);
            audio_extn_dev_arbi_release(snd_device);
            audio_extn_sound_trigger_update_device_status(snd_device, ST_EVENT_SND_DEVICE_FREE);
            audio_extn_listen_update_device_status(snd_device, LISTEN_EVENT_SND_DEVICE_FREE);
            goto err;
        }""")
    # Do not stack unverified native-mode routes over ESS.
    s = replace(s, """        if (SND_DEVICE_OUT_HEADPHONES == snd_device &&
            !adev->native_playback_enabled &&""",
        """        if (SND_DEVICE_OUT_HEADPHONES == snd_device &&
            !adev->anna_ess_selected &&
            !adev->native_playback_enabled &&""")
    s = replace(s, "int select_devices(struct audio_device *adev, audio_usecase_t uc_id)",
        """/* Initial anna scope: C's packed PCM24 wired DIRECT profiles. */
static bool anna_hires_direct(const struct stream_out *out)
{
    return (out->flags & AUDIO_OUTPUT_FLAG_DIRECT) &&
           out->format == AUDIO_FORMAT_PCM_24_BIT_PACKED &&
           (out->sample_rate == 96000 || out->sample_rate == 192000);
}

static bool anna_hires_request_ok(const struct stream_out *out)
{
    return out->devices == AUDIO_DEVICE_OUT_WIRED_HEADPHONE &&
           out->channel_mask == AUDIO_CHANNEL_OUT_STEREO &&
           out->dev->mode == AUDIO_MODE_NORMAL &&
           property_get_bool("vendor.audio.anna.dac.ready", false) &&
           property_get_bool("vendor.audio.anna.dac.requested", false);
}

int select_devices(struct audio_device *adev, audio_usecase_t uc_id)""")
    s = replace(s, """    ATRACE_BEGIN("start_output_stream");
    if ((out->usecase < 0)""", """    ATRACE_BEGIN("start_output_stream");
    if (anna_hires_direct(out) && !anna_hires_request_ok(out)) {
        ALOGW("anna DAC: refusing unreviewed hi-res DIRECT destination/state");
        ret = -ENODEV;
        goto error_config;
    }
    if ((out->usecase < 0)""")
    # For normal start, check selected sound device, refcount and route state
    # before opening the transport. Do not claim that a flag proves clock.
    s = replace(s, """    } else {
         select_devices(adev, out->usecase);
    }

    if (out->usecase == USECASE_INCALL_MUSIC_UPLINK ||""",
        """    } else {
         int route_status = select_devices(adev, out->usecase);
         if (anna_hires_direct(out) &&
             (route_status < 0 || !adev->anna_ess_selected ||
              uc_info->out_snd_device != SND_DEVICE_OUT_HEADPHONES ||
              adev->snd_dev_ref_cnt[SND_DEVICE_OUT_HEADPHONES] <= 0)) {
             ALOGE("anna DAC: hi-res DIRECT route not selected");
             ret = -ENODEV;
             goto error_open;
         }
    }

    if (out->usecase == USECASE_INCALL_MUSIC_UPLINK ||""")
    # When a DIRECT stream is redirected/detached, stop instead of passing
    # its packed high-rate frames to a different endpoint. Use the existing
    # standby implementation with its own lock ordering.
    s = replace(s, """        val = atoi(value);
        lock_output_stream(out);
        pthread_mutex_lock(&adev->lock);""",
        """        val = atoi(value);
        lock_output_stream(out);
        pthread_mutex_lock(&adev->lock);
        if (anna_hires_direct(out) && val != AUDIO_DEVICE_OUT_WIRED_HEADPHONE) {
            out->devices = val;
            pthread_mutex_unlock(&adev->lock);
            pthread_mutex_unlock(&out->lock);
            out_standby(stream);
            ret = -ENODEV;
            goto routing_fail;
        }""")
    s = replace(s, """    ATRACE_BEGIN("out_write");
    lock_output_stream(out);""", """    ATRACE_BEGIN("out_write");
    lock_output_stream(out);
    if (anna_hires_direct(out) && out->devices != AUDIO_DEVICE_OUT_WIRED_HEADPHONE) {
        pthread_mutex_unlock(&out->lock);
        ATRACE_END();
        return -ENODEV;
    }""")
    s = replace(s, "    amplifier_set_parameters(parms);",
        """    int anna_amp_rc = amplifier_set_parameters(parms);
    if (anna_amp_rc < 0 &&
        str_parms_get_str(parms, "hifi_dac", value, sizeof(value)) >= 0)
        status = anna_amp_rc;""")
    q[p] = s
    return l, q


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--lge", type=Path, required=True)
    p.add_argument("--qcom", type=Path, required=True)
    p.add_argument("--apply", action="store_true")
    p.add_argument("--config", type=Path)
    p.add_argument("--policy", type=Path, help="C-owned installed audio policy XML")
    args = p.parse_args()
    if args.lge.resolve() == args.qcom.resolve():
        p.error("separate isolated source trees required")
    for key, tree in (("lge", args.lge), ("qcom", args.qcom)):
        if git(tree, "rev-parse", "HEAD") != PINS[key] or git(tree, "status", "--porcelain"):
            p.error("expected exact clean " + key + " tree at " + PINS[key])
    l, q = plan(args.lge, args.qcom)
    if args.apply:
        if not args.config:
            p.error("--apply requires local reviewed config directory")
        header = make_header(args.config, json.loads((args.config / "review.json").read_text()), args.policy)
        if (args.config / "dac_plugin.h").read_text() != header:
            p.error("generated route header mismatch")
        q["hal/anna_dac_config.h"] = header
        for tree, changes in ((args.lge, l), (args.qcom, q)):
            for path, text in changes.items():
                (tree / path).write_text(text)
            git(tree, "diff", "--check")
        print("Applied candidate to isolated sources; Android compilation/device tests still required.")
    else:
        print("Pinned source transform anchors checked (no writes):", len(l) + len(q))
    return 0


if __name__ == "__main__":
    sys.exit(main())
