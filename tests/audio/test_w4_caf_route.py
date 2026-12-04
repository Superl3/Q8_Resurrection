#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""R1-A02: original adapter vs actual downstream CAF endpoint functions.
The shared-backend call order is modeled; this does not execute Android,
the whole check_usecases_codec_backend(), a DSP or a physical mixer.
"""
import argparse
from pathlib import Path
import subprocess
import tempfile
from test_w4_caf_backend import function

STUBS = r"""
#include <assert.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <errno.h>
#include <stddef.h>
typedef int snd_device_t;
enum {SND_DEVICE_MIN=0,SND_DEVICE_OUT_BEGIN=1,SND_DEVICE_OUT_HEADPHONES=2,
      SND_DEVICE_OUT_SPEAKER=3,SND_DEVICE_OUT_BT_A2DP=4,SND_DEVICE_OUT_HDMI=5,
      SND_DEVICE_OUT_DISPLAY_PORT=6,SND_DEVICE_OUT_END=20,
      SND_DEVICE_IN_HANDSET_6MIC=21,SND_DEVICE_IN_HANDSET_QMIC=22,SND_DEVICE_MAX=30};
#define DEVICE_NAME_MAX_SIZE 128
#define AUDIO_MODE_NORMAL 0
#define ANNA_DAC_CONFIG_REVIEWED 1
#define DEFAULT_BACKEND "headphones"
#define DEFAULT_INTERFACE "SLIMBUS_6_RX"
#define ESS_BYPASS_MODE_MIXER_PATH "headphones"
#define HIFI_DAC_BACKEND "headphones tert-mi2s-headphones"
#define HIFI_DAC_INTERFACE "SEC_MI2S_RX"
#define ESS_HIFI_MODE_MIXER_PATH "anna-ess-normal"
#define ALOGD(...) ((void)0)
#define ALOGV(...) ((void)0)
#define ALOGI(...) ((void)0)
#define ALOGE(...) ((void)0)
#define ST_EVENT_SND_DEVICE_BUSY 1
#define ST_EVENT_SND_DEVICE_FREE 2
#define LISTEN_EVENT_SND_DEVICE_BUSY 1
#define LISTEN_EVENT_SND_DEVICE_FREE 2
struct audio_device {
    void *platform,*audio_route,*active_input;
    int snd_dev_ref_cnt[SND_DEVICE_MAX],mode,usecase_list;
    bool anna_ess_selected,anna_ess_applied,native_playback_enabled,
         is_channel_status_set,asrc_mode_enabled;
    unsigned int anna_route_depth;
    bool anna_route_prepared,anna_ess_faulted;
    int anna_backend_error;
};
int disable_snd_device(struct audio_device *adev,snd_device_t snd_device);
static bool requested=true,ready=true,fail_backend,fail_apply,fail_reset;
static const char *tag=DEFAULT_BACKEND,*iface=DEFAULT_INTERFACE;
static char applied[128],reset[128];
static unsigned int apply_count,reset_count;
static bool property_get_bool(const char *key,bool fallback)
{ (void)fallback; return strstr(key,"requested") ? requested : ready; }
static int property_set(const char *key,const char *value)
{ (void)key; requested=!strcmp(value,"true"); return 0; }
struct amplifier_device { int unused; };
typedef struct { struct amplifier_device base; struct audio_device *adev; } lge_amplifier_device_t;
struct str_parms { int unused; };
static int str_parms_get_str(struct str_parms *p,const char *key,char *v,int n)
{ (void)p;(void)key;(void)v;(void)n;return -1; }
static bool list_empty(const int *list) { (void)list;return true; }
static int platform_set_snd_device_backend(snd_device_t d,const char *t,const char *i)
{ assert(d==SND_DEVICE_OUT_HEADPHONES);if(fail_backend)return -ENOMEM;tag=t;iface=i;return 0; }
static int platform_get_snd_device_name_extn(void *p,snd_device_t d,char *name)
{ (void)p;strcpy(name,d==SND_DEVICE_OUT_HEADPHONES?"headphones":"speaker");return 0; }
static size_t strlcpy(char *out,const char *in,size_t n)
{ size_t len=strlen(in);if(n){size_t k=len<n-1?len:n-1;memcpy(out,in,k);out[k]=0;}return len; }
static int audio_route_apply_and_update_path(void *r,const char *p)
{ (void)r;strcpy(applied,p);++apply_count;return fail_apply?-EIO:0; }
static int audio_route_reset_and_update_path(void *r,const char *p)
{ (void)r;strcpy(reset,p);++reset_count;return fail_reset?-EIO:0; }
#define platform_split_snd_device(...) (-EINVAL)
#define audio_extn_spkr_prot_is_enabled(...) false
#define audio_extn_spkr_prot_calib_cancel(...) ((void)0)
#define platform_can_enable_spkr_prot_on_device(...) false
#define platform_get_spkr_prot_acdb_id(...) 0
#define platform_get_snd_device_acdb_id(...) 0
#define audio_extn_dev_arbi_acquire(...) ((void)0)
#define audio_extn_dev_arbi_release(...) ((void)0)
#define audio_extn_spkr_prot_start_processing(...) 0
#define audio_extn_spkr_prot_stop_processing(...) ((void)0)
#define audio_extn_a2dp_start_playback(...) 0
#define audio_extn_a2dp_stop_playback(...) ((void)0)
#define audio_extn_sound_trigger_update_device_status(...) ((void)0)
#define audio_extn_listen_update_device_status(...) ((void)0)
#define amplifier_enable_devices(...) ((void)0)
#define audio_is_true_native_stream_active(...) false
#define audio_extn_ffv_get_stream(...) ((void*)0)
#define audio_extn_ffv_init_ec_ref_loopback(...) ((void)0)
#define audio_extn_ffv_deinit_ec_ref_loopback(...) ((void)0)
#define platform_set_swap_channels(...) ((void)0)
#define disable_asrc_mode(...) ((void)0)
#define audio_extn_utils_release_snd_device(...) ((void)0)
"""
OLD = r"""
#include "route_policy.h"
#include "amplifier_adapter.inc"
int main(void)
{
    struct audio_device adev={0};
    lge_amplifier_device_t amp={.adev=&adev};
    snd_device_t hp=SND_DEVICE_OUT_HEADPHONES;
    assert(lge_amplifier_set_output_devices(&amp.base,hp)==0);
    adev.snd_dev_ref_cnt[hp]=1;
    assert(adev.anna_ess_selected);
    assert(lge_amplifier_set_output_devices(&amp.base,hp)==0);
    adev.snd_dev_ref_cnt[hp]=0;
    assert(anna_enable_output_devices(&amp.base,hp,false)==0);
    assert(anna_enable_output_devices(&amp.base,hp,true)==0);
    adev.snd_dev_ref_cnt[hp]=1;
    adev.snd_dev_ref_cnt[hp]++;
    assert(requested && !adev.anna_ess_selected && adev.snd_dev_ref_cnt[hp]==2);
    puts("REPRODUCED R1-A02: requested=1 selected=0 refs=2");
    return 0;
}
"""
NEW = r"""
int main(void)
{
    struct audio_device adev={0};
    snd_device_t hp=SND_DEVICE_OUT_HEADPHONES;
    assert(anna_prepare_headphones(&adev)==0);
    assert(enable_snd_device(&adev,hp)==0);
    assert(adev.anna_ess_selected && adev.anna_ess_applied && adev.snd_dev_ref_cnt[hp]==1);
    assert(!strcmp(tag,HIFI_DAC_BACKEND) && !strcmp(iface,HIFI_DAC_INTERFACE));
    assert(!strcmp(applied,ESS_HIFI_MODE_MIXER_PATH));
    assert(enable_snd_device(&adev,hp)==0);
    assert(adev.snd_dev_ref_cnt[hp]==2 && apply_count==1);
    adev.anna_route_depth=2;
    assert(disable_snd_device(&adev,hp)==0 && adev.anna_ess_applied);
    assert(disable_snd_device(&adev,hp)==0);
    assert(adev.anna_ess_selected && !adev.anna_ess_applied && adev.snd_dev_ref_cnt[hp]==0);
    assert(!strcmp(reset,ESS_HIFI_MODE_MIXER_PATH));
    assert(enable_snd_device(&adev,hp)==0 && enable_snd_device(&adev,hp)==0);
    assert(anna_end_routing(&adev)==0 && anna_end_routing(&adev)==0);
    assert(adev.anna_ess_selected && adev.anna_ess_applied && adev.snd_dev_ref_cnt[hp]==2);
    assert(apply_count==2 && reset_count==1);
    assert(disable_snd_device(&adev,hp)==0 && adev.anna_ess_selected);
    assert(disable_snd_device(&adev,hp)==0 && !adev.anna_ess_selected && !adev.anna_ess_applied);
    assert(!strcmp(tag,DEFAULT_BACKEND) && requested);
    fail_apply=true;
    assert(enable_snd_device(&adev,hp)==-EIO);
    assert(!adev.anna_ess_selected && !adev.anna_ess_applied && adev.snd_dev_ref_cnt[hp]==0);
    assert(!strcmp(reset,ESS_HIFI_MODE_MIXER_PATH));
    fail_apply=false; fail_backend=true;
    assert(enable_snd_device(&adev,hp)==-ENOMEM && adev.snd_dev_ref_cnt[hp]==0);
    fail_backend=false;
    assert(enable_snd_device(&adev,hp)==0 && adev.anna_ess_applied);
    requested=false;
    assert(enable_snd_device(&adev,hp)==-EBUSY && adev.snd_dev_ref_cnt[hp]==1);
    requested=true;
    assert(disable_snd_device(&adev,hp)==0);
    adev.snd_dev_ref_cnt[SND_DEVICE_OUT_SPEAKER]=1;
    assert(enable_snd_device(&adev,hp)==0 && !adev.anna_ess_selected);
    assert(!strcmp(applied,ESS_BYPASS_MODE_MIXER_PATH));
    assert(disable_snd_device(&adev,hp)==0);
    assert(anna_end_routing(&adev)==-EINVAL && adev.anna_route_depth==0);
    /* Freeze bypass selected before a shared speaker disappears. */
    adev.anna_route_depth=1;
    assert(anna_prepare_headphones(&adev)==0 && adev.anna_route_prepared && !adev.anna_ess_selected);
    adev.snd_dev_ref_cnt[SND_DEVICE_OUT_SPEAKER]=0;
    assert(enable_snd_device(&adev,hp)==0 && !adev.anna_ess_selected);
    assert(anna_end_routing(&adev)==0 && !adev.anna_route_prepared);
    assert(disable_snd_device(&adev,hp)==0);
    assert(enable_snd_device(&adev,hp)==0 && adev.anna_ess_applied);
    assert(enable_snd_device(&adev,SND_DEVICE_OUT_SPEAKER)==-EBUSY);
    assert(adev.snd_dev_ref_cnt[SND_DEVICE_OUT_SPEAKER]==0);
    fail_reset=true;
    assert(disable_snd_device(&adev,hp)==-EIO);
    assert(adev.anna_ess_faulted && adev.snd_dev_ref_cnt[hp]==0);
    fail_reset=false;
    assert(enable_snd_device(&adev,hp)==-EIO);
    puts("PASS frozen mapping, speaker conflict, reset failure and fault latch");
    puts("PASS actual CAF endpoints: nested reroute, overlap, last close, apply/backend failure, retry, speaker-first bypass");
    return 0;
}
"""
def compile_run(src,cc,include):
    with tempfile.TemporaryDirectory() as d:
        p=Path(d)
        (p/"source.c").write_text(src)
        subprocess.run([cc,"-std=c11","-Wall","-Wextra","-Werror",
                        "-Wno-unused-function","-Wno-unused-parameter","-Wno-unused-variable","-Wno-unused-but-set-variable",
                        "-I",str(include),str(p/"source.c"),"-o",str(p/"test")],check=True)
        subprocess.run([str(p/"test")],check=True)

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--caf",type=Path,required=True)
    parser.add_argument("--cc",default="cc")
    args=parser.parse_args()
    include=Path(__file__).resolve().parents[2]/"audio/anna"
    compile_run(STUBS+OLD,args.cc,include)
    src=(args.caf/"hal/audio_hw.c").read_text()
    funcs=[function(src,s) for s in ("static int anna_prepare_headphones(",
        "static int anna_release_headphones(","static int anna_end_routing(",
        "int enable_snd_device(","int disable_snd_device(")]
    compile_run(STUBS+"\n".join(funcs)+NEW,args.cc,include)
