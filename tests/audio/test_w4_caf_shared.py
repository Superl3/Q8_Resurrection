#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Compile CAF's actual shared backend dispatcher, derive, endpoint and
ESS rollback functions. Android framework/DSP/mixer dependencies are stubs.
"""
import argparse
from pathlib import Path
from test_w4_caf_backend import function
from test_w4_caf_route import STUBS, compile_run

# Model the Android list layout, not the implementation being tested.
BASE = STUBS.replace("#include <stddef.h>", """
#include <stddef.h>
struct listnode { struct listnode *next, *prev; };
#define list_for_each(n,h) for ((n)=(h)->next;(n)!=(h);(n)=(n)->next)
#define node_to_item(node,type,member) ((type*)((char*)(node)-offsetof(type,member)))
""").replace("int snd_dev_ref_cnt[SND_DEVICE_MAX],mode,usecase_list;",
             "int snd_dev_ref_cnt[SND_DEVICE_MAX],mode; struct listnode usecase_list;")
BASE = BASE.replace("static bool list_empty(const int *list)", "static bool list_empty(const struct listnode *list)")
BASE = BASE.replace("static bool requested=true,ready=true,fail_backend,fail_apply,fail_reset;",
                    "static bool requested=true,ready=true,fail_backend,fail_apply,fail_reset; static int fail_apply_at;")
BASE = BASE.replace("return fail_apply?-EIO:0;", "return (fail_apply || (fail_apply_at && (int)apply_count==fail_apply_at))?-EIO:0;")
BASE += r"""
typedef unsigned int audio_devices_t;
enum {SND_DEVICE_NONE=0,SND_DEVICE_OUT_SPEAKER_AND_BT_A2DP=7,
      PCM_PLAYBACK=1,PCM_CAPTURE,VOICE_CALL,VOIP_CALL,TRANSCODE_LOOPBACK,
      USECASE_INVALID=-1,USECASE_AUDIO_PLAYBACK_FM=5,
      USECASE_AUDIO_PLAYBACK_VOIP=6,AUDIO_USECASE_MAX=8};
#define MIXER_PATH_MAX_LENGTH 128
#define AUDIO_DEVICE_OUT_ALL_CODEC_BACKEND 1
#define AUDIO_DEVICE_OUT_AUX_DIGITAL 2
#define AUDIO_DEVICE_OUT_USB_DEVICE 4
#define AUDIO_DEVICE_OUT_USB_HEADSET 8
#define AUDIO_DEVICE_OUT_ALL_A2DP 16
#define AUDIO_DEVICE_OUT_ALL_SCO 32
#define ST_EVENT_STREAM_BUSY 1
#define ST_EVENT_STREAM_FREE 2
#define LISTEN_EVENT_STREAM_BUSY 1
#define LISTEN_EVENT_STREAM_FREE 2
#define AUDIO_DEVICE_OUT_WIRED_HEADPHONE 1
#define AUDIO_FORMAT_PCM_16_BIT 1
#define AUDIO_CHANNEL_OUT_STEREO 3
#define AUDIO_OUTPUT_FLAG_DIRECT 1
#define AUDIO_OUTPUT_FLAG_COMPRESS_OFFLOAD 2
struct stream_out { audio_devices_t devices; int stream;
    unsigned int sample_rate,format,channel_mask,flags; bool anna_route_lost;
    float volume_l,volume_r; bool pspd_coeff_sent; void *compr; };
struct stream_inout { struct {audio_devices_t devices;} out_config; };
struct audio_usecase {
    struct listnode list;
    int id,type; snd_device_t out_snd_device,in_snd_device;
    audio_devices_t devices;
    union {struct stream_out *out;struct stream_inout *inout;} stream;
};
struct audio_backend_cfg { unsigned int sample_rate,channels,bit_width;
    bool passthrough_enabled; int format; };
static struct audio_backend_cfg backend={48000,2,16,false,1};
static unsigned int next_rate=96000;
static int cfg_error,restore_error,restore_calls;
static bool force_cfg=true;
static bool route_active[AUDIO_USECASE_MAX];
static const char *const use_case_table[AUDIO_USECASE_MAX]={
    "deep-buffer-playback","low-latency-playback","third-playback",
    "fourth-playback","fifth-playback","fm","voip","other"};
#define ALOGW(...) ((void)0)
#define audio_extn_dolby_ds2_set_endpoint(...) ((void)0)
#define audio_extn_sound_trigger_update_stream_status(...) ((void)0)
#define audio_extn_listen_update_stream_status(...) ((void)0)
#define audio_extn_utils_send_app_type_cfg(...) ((void)0)
#define audio_extn_utils_send_audio_calibration(...) ((void)0)
#define is_offload_usecase(...) false
#define audio_extn_utils_compress_set_clk_rec_mode(...) ((void)0)
#define audio_extn_set_custom_mtmx_params(...) ((void)0)
#define audio_extn_fm_set_parameters(...) ((void)0)
#define str_parms_create_str(...) ((struct str_parms*)0)
#define str_parms_destroy(...) ((void)0)
#define audio_extn_a2dp_is_force_device_switch(...) false
#define platform_get_snd_device_name(...) "device"
#define platform_switch_voice_call_device_post(...) 0
#define platform_get_input_snd_device(...) 0
#define out_set_voip_volume(...) ((void)0)
#define popcount(v) __builtin_popcount(v)
#define platform_check_backends_match(a,b) ((a)==(b))
static void platform_add_backend_name(char *p,snd_device_t d,struct audio_usecase *uc)
{ (void)uc; if(d==SND_DEVICE_OUT_HEADPHONES){strcat(p," ");strcat(p,tag);} }
static int platform_get_codec_backend_cfg(struct audio_device *d,snd_device_t s,struct audio_backend_cfg *cfg)
{ (void)d;assert(s==SND_DEVICE_OUT_HEADPHONES);*cfg=backend;return 0; }
static int platform_restore_anna_backend_cfg(struct audio_device *d,snd_device_t s,struct audio_backend_cfg cfg)
{ (void)d;assert(s==SND_DEVICE_OUT_HEADPHONES);++restore_calls;if(restore_error)return restore_error;backend=cfg;return 0; }
static bool platform_check_and_set_codec_backend_cfg(struct audio_device *d,struct audio_usecase *uc,snd_device_t s)
{ (void)uc;assert(s==SND_DEVICE_OUT_HEADPHONES);
  if(force_cfg || cfg_error) backend.sample_rate=next_rate;
  d->anna_backend_error=cfg_error;return force_cfg && !cfg_error; }
static void list_init(struct listnode *n){n->next=n;n->prev=n;}
static void list_add(struct listnode *h,struct listnode *n)
{ n->prev=h->prev;n->next=h;h->prev->next=n;h->prev=n; }
"""
MAIN = r"""
int main(void)
{
    struct audio_device adev={0};
    struct stream_out streams[3]={0};
    struct audio_usecase uc[3]={0};
    snd_device_t hp=SND_DEVICE_OUT_HEADPHONES;
    list_init(&adev.usecase_list);
    for(int i=0;i<3;i++){
        streams[i]=(struct stream_out){.devices=1,.sample_rate=48000,.format=1,.channel_mask=3};
        uc[i].id=i;uc[i].type=PCM_PLAYBACK;uc[i].devices=1;uc[i].stream.out=&streams[i];
        list_add(&adev.usecase_list,&uc[i].list);
    }
    assert(anna_prepare_headphones(&adev)==0);
    assert(anna_attach_ess_usecase(&adev,&uc[0])==0);
    assert(anna_attach_ess_usecase(&adev,&uc[1])==0);
    assert(adev.snd_dev_ref_cnt[hp]==2 && adev.anna_ess_selected && adev.anna_ess_applied);
    streams[2].sample_rate=96000;
    assert(check_usecases_codec_backend(&adev,&uc[2],hp)==-ENODEV);
    streams[2].sample_rate=48000;streams[2].flags=AUDIO_OUTPUT_FLAG_DIRECT;
    assert(check_usecases_codec_backend(&adev,&uc[2],hp)==-ENODEV);
    streams[2].flags=0;
    assert(adev.snd_dev_ref_cnt[hp]==2 && backend.sample_rate==48000);
    /* Run the actual CAF dispatcher, not a modeled disable/enable sequence. */
    assert(check_usecases_codec_backend(&adev,&uc[2],hp)==0);
    assert(backend.sample_rate==96000 && adev.snd_dev_ref_cnt[hp]==2);
    assert(uc[0].out_snd_device==hp && uc[1].out_snd_device==hp);
    assert(adev.anna_route_depth==0 && !adev.anna_route_prepared);
    /* Fail the second stream route after the first stream was reattached. */
    next_rate=192000;fail_apply_at=apply_count+3;
    assert(check_usecases_codec_backend(&adev,&uc[2],hp)==-EIO);
    assert(restore_calls==1 && backend.sample_rate==96000);
    assert(uc[0].out_snd_device==hp && uc[1].out_snd_device==hp);
    assert(adev.snd_dev_ref_cnt[hp]==2 && adev.anna_ess_applied && !adev.anna_ess_faulted);
    assert(!streams[0].anna_route_lost && !streams[1].anna_route_lost);
    assert(adev.anna_route_depth==0 && !adev.anna_route_prepared);
    fail_apply_at=0;
    /* Partial BE write failure before reattachment, still restore old config. */
    cfg_error=-EIO;
    assert(check_usecases_codec_backend(&adev,&uc[2],hp)==-EIO);
    assert(restore_calls==2 && backend.sample_rate==96000 && adev.snd_dev_ref_cnt[hp]==2);
    assert(uc[0].out_snd_device==hp && uc[1].out_snd_device==hp);
    cfg_error=0;force_cfg=false;
    unsigned before=apply_count;
    assert(check_usecases_codec_backend(&adev,&uc[2],hp)==0 && apply_count==before);
    /* Rollback failure must leave no falsely attached stream. */
    force_cfg=true;cfg_error=-EIO;restore_error=-EIO;
    assert(check_usecases_codec_backend(&adev,&uc[2],hp)==-EIO);
    assert(adev.anna_ess_faulted && adev.snd_dev_ref_cnt[hp]==0);
    assert(uc[0].out_snd_device==SND_DEVICE_NONE && uc[1].out_snd_device==SND_DEVICE_NONE);
    assert(streams[0].anna_route_lost && streams[1].anna_route_lost);
    assert(!adev.anna_ess_applied && !adev.anna_ess_selected && adev.anna_route_depth==0);
    assert(enable_snd_device(&adev,hp)==-EIO);
    puts("PASS actual CAF shared dispatcher: force reroute, second-stream failure rollback, partial BE failure rollback, no-change, failed rollback fault latch");
    return 0;
}
"""
if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--caf",type=Path,required=True)
    parser.add_argument("--cc",default="cc")
    args=parser.parse_args()
    src=(args.caf/"hal/audio_hw.c").read_text()
    names=("int enable_audio_route(","int disable_audio_route(",
        "static int anna_prepare_headphones(","static int anna_release_headphones(",
        "static int anna_end_routing(","int enable_snd_device(","int disable_snd_device(",
        "static snd_device_t derive_playback_snd_device(",
        "static bool anna_normal_playback(","static int anna_attach_ess_usecase(","static int anna_detach_ess_usecase(",
        "static int anna_reconfigure_ess_backend(","static int check_usecases_codec_backend(")
    funcs=[function(src,name) for name in names]
    compile_run(BASE+"\n".join(funcs)+MAIN,args.cc,Path(__file__).parent)
