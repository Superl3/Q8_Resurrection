#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Host-compile actual CAF functions with mixer stubs, not a hardware test."""
import argparse
from pathlib import Path
import subprocess
import tempfile

PIN = "560c079979144611f90e32f5a7485e631ef022c9"
SOURCE = "hal/msm8974/platform.c"

def function(src, signature):
    i = src.index(signature)
    j = src.index("{", i)
    depth = 1
    k = j + 1
    while depth:
        if src[k] == "{": depth += 1
        elif src[k] == "}": depth -= 1
        k += 1
    return src[i:k] + "\n"

STUBS = r"""
#include <assert.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <errno.h>
typedef int snd_device_t;
typedef int audio_format_t;
enum {SND_DEVICE_OUT_BEGIN=1, SND_DEVICE_OUT_HEADPHONES=2,
      SND_DEVICE_OUT_SPEAKER=3, SND_DEVICE_OUT_END=20,
      SND_DEVICE_IN_BEGIN=21, SND_DEVICE_IN_END=30, SND_DEVICE_MAX=31};
enum {DEFAULT_CODEC_BACKEND=0, DSD_NATIVE_BACKEND=1,
      HEADPHONE_44_1_BACKEND=2, HEADPHONE_BACKEND=3, HDMI_RX_BACKEND,
      DISP_PORT_RX_BACKEND, USB_AUDIO_RX_BACKEND, DEFAULT_CODEC_TX_BACKEND,
      USB_AUDIO_TX_BACKEND, BT_SCO_TX_BACKEND, HDMI_TX_BACKEND, BACKEND_COUNT};
enum {AUDIO_FORMAT_INVALID=-1, AUDIO_FORMAT_PCM=0, AUDIO_FORMAT_PCM_16_BIT=1,
      AUDIO_FORMAT_PCM_32_BIT=3, AUDIO_FORMAT_PCM_8_24_BIT=4,
      AUDIO_FORMAT_PCM_24_BIT_PACKED=6, AUDIO_FORMAT_MAIN_MASK=0xff000000};
static const char *backend_tag_table[SND_DEVICE_MAX];
static const char *hw_interface_table[SND_DEVICE_MAX];
#define ALOGV(...) ((void)0)
#define ALOGD(...) ((void)0)
#define ALOGI(...) ((void)0)
#define ALOGW(...) ((void)0)
#define ALOGE(...) ((void)0)
struct audio_backend_cfg {
    unsigned int bit_width,sample_rate,channels;
    audio_format_t format;
    bool passthrough_enabled;
    char *bitwidth_mixer_ctl,*samplerate_mixer_ctl,*channels_mixer_ctl;
};
struct audio_device_config_param { bool use_client_dev_cfg;
    struct audio_backend_cfg dev_cfg_params; };
struct platform_data { struct audio_backend_cfg current_backend_cfg[BACKEND_COUNT]; };
struct audio_device { void *platform; void *mixer;
    struct audio_device_config_param device_cfg_params[BACKEND_COUNT]; };
struct mixer_ctl { const char *name; };
static struct mixer_ctl control;
static const char *fail_name;
static const char *names[32],*values[32];
static unsigned int calls;
static struct mixer_ctl *mixer_get_ctl_by_name(void *mixer,const char *name)
{ (void)mixer; control.name=name; return &control; }
static int mixer_ctl_set_enum_by_string(struct mixer_ctl *ctl,const char *value)
{
    assert(calls<32);
    names[calls]=ctl->name; values[calls++]=value;
    printf("%s -> %s%s\n",ctl->name,value,
           fail_name && !strcmp(fail_name,ctl->name) ? " (injected failure)" : "");
    return fail_name && !strcmp(fail_name,ctl->name) ? -EIO : 0;
}
static void platform_set_edid_channels_configuration(void *platform,
    int channels,int index,snd_device_t device)
{ (void)platform;(void)channels;(void)index;(void)device; }
"""
MAIN = r"""
int main(void)
{
    snd_device_t hp=SND_DEVICE_OUT_HEADPHONES;
    struct platform_data data={0};
    struct audio_device adev={.platform=&data};
    struct audio_backend_cfg cfg={.bit_width=24,.sample_rate=96000,
          .channels=2,.format=AUDIO_FORMAT_PCM_24_BIT_PACKED};
    data.current_backend_cfg[DEFAULT_CODEC_BACKEND]=(struct audio_backend_cfg)
        {.bit_width=16,.sample_rate=48000,.channels=2,
         .bitwidth_mixer_ctl="SLIM_0_RX Format",.samplerate_mixer_ctl="SLIM_0_RX SampleRate"};
    data.current_backend_cfg[HEADPHONE_BACKEND]=(struct audio_backend_cfg)
        {.bit_width=16,.sample_rate=48000,.channels=2,
         .bitwidth_mixer_ctl="SLIM_6_RX Format",.samplerate_mixer_ctl="SLIM_6_RX SampleRate"};
    backend_tag_table[hp]="headphones";
    hw_interface_table[hp]="SLIMBUS_6_RX";
    assert(platform_get_backend_index(hp)==HEADPHONE_BACKEND);
    backend_tag_table[hp]="headphones tert-mi2s-headphones";
    hw_interface_table[hp]="SEC_MI2S_RX";
    printf("ESS index=%d\n",platform_get_backend_index(hp));
#if FIXED
    assert(platform_get_backend_index(hp)==HEADPHONE_BACKEND);
    assert(platform_set_codec_backend_cfg(&adev,hp,cfg)==0);
    assert(calls==2 && !strcmp(names[0],"SLIM_6_RX Format") && !strcmp(values[0],"S24_LE"));
    assert(!strcmp(names[1],"SLIM_6_RX SampleRate") && !strcmp(values[1],"KHZ_96"));
    cfg.sample_rate=192000;
    assert(platform_set_codec_backend_cfg(&adev,hp,cfg)==0);
    assert(calls==3 && !strcmp(values[2],"KHZ_192"));
    fail_name="SLIM_6_RX SampleRate"; cfg.sample_rate=48000;
    assert(platform_set_codec_backend_cfg(&adev,hp,cfg)==-EIO);
    assert(data.current_backend_cfg[HEADPHONE_BACKEND].sample_rate==192000);
    fail_name=NULL;
    assert(platform_set_codec_backend_cfg(&adev,hp,cfg)==0);
    assert(!strcmp(values[calls-1],"KHZ_48"));
    backend_tag_table[hp]="headphones"; hw_interface_table[hp]="SLIMBUS_6_RX";
    assert(platform_set_codec_backend_cfg(&adev,hp,cfg)==0);
    assert(!strcmp(values[calls-1],"S24_3LE"));
    backend_tag_table[hp]="headphones tert-mi2s-headphones"; hw_interface_table[hp]="SEC_MI2S_RX";
    fail_name="SLIM_6_RX Format";
    assert(platform_set_codec_backend_cfg(&adev,hp,cfg)==-EIO);
    assert(data.current_backend_cfg[HEADPHONE_BACKEND].format==AUDIO_FORMAT_PCM_24_BIT_PACKED);
    fail_name=NULL;
    assert(platform_set_codec_backend_cfg(&adev,hp,cfg)==0);
    assert(!strcmp(values[calls-1],"S24_LE"));
    /* Rollback must rewrite both controls despite unchanged cache and
       must not let the client override replace the saved configuration. */
    struct audio_backend_cfg saved=cfg;
    saved.sample_rate=48000; saved.bit_width=16; saved.format=AUDIO_FORMAT_PCM_16_BIT;
    adev.device_cfg_params[HEADPHONE_BACKEND].use_client_dev_cfg=true;
    adev.device_cfg_params[HEADPHONE_BACKEND].dev_cfg_params=cfg;
    unsigned int before=calls;
    assert(platform_restore_anna_backend_cfg(&adev,hp,saved)==0);
    assert(calls==before+2 && !strcmp(values[before],"S16_LE") && !strcmp(values[before+1],"KHZ_48"));
    assert(adev.device_cfg_params[HEADPHONE_BACKEND].use_client_dev_cfg);
    adev.device_cfg_params[HEADPHONE_BACKEND].use_client_dev_cfg=false;
    data.current_backend_cfg[HEADPHONE_BACKEND].bitwidth_mixer_ctl="INT0_MI2S_RX Format";
    assert(platform_set_codec_backend_cfg(&adev,hp,cfg)==-EINVAL);
    hw_interface_table[hp]="SLIMBUS_6_RX";
    assert(platform_get_backend_index(hp)==DEFAULT_CODEC_BACKEND);
    backend_tag_table[hp]="headphones-44.1";
    assert(platform_get_backend_index(hp)==HEADPHONE_44_1_BACKEND);
    backend_tag_table[hp]="headphones-dsd";
    assert(platform_get_backend_index(hp)==DSD_NATIVE_BACKEND);
    puts("PASS patched CAF index, format, rate transitions and failed write cache");
#else
    assert(platform_get_backend_index(hp)==DEFAULT_CODEC_BACKEND);
    assert(platform_set_codec_backend_cfg(&adev,hp,cfg)==0);
    assert(calls==2 && !strcmp(names[0],"SLIM_0_RX Format") && !strcmp(values[0],"S24_3LE"));
    assert(!strcmp(names[1],"SLIM_0_RX SampleRate"));
    puts("REPRODUCED original R1-A01");
#endif
    return 0;
}
"""

def run(src, fixed, cc):
    funcs = []
    if fixed:
        for sig in ("static bool anna_is_ess_backend(", "static const char *anna_backend_pcm24_format(",
                    "static audio_format_t headphone_be_format("):
            funcs.append(function(src,sig))
    funcs += [function(src,"int platform_get_backend_index("),
              function(src,"static int platform_set_codec_backend_cfg(")]
    if fixed:
        funcs.append(function(src,"int platform_restore_anna_backend_cfg("))
    with tempfile.TemporaryDirectory() as temp:
        p = Path(temp)
        (p/"source.c").write_text(STUBS + "\n".join(funcs) + MAIN)
        subprocess.run([cc,"-std=c11","-Wall","-Wextra","-Werror",
                        "-Wno-implicit-fallthrough","-Wno-unused-parameter",
                        f"-DFIXED={int(fixed)}",str(p/"source.c"),"-o",str(p/"test")],check=True)
        subprocess.run([str(p/"test")],check=True)

if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--caf",type=Path,required=True)
    parser.add_argument("--cc",default="cc")
    args=parser.parse_args()
    baseline=subprocess.check_output(["git","-C",str(args.caf),"show",PIN+":"+SOURCE],text=True)
    run(baseline,False,args.cc)
    run((args.caf/SOURCE).read_text(),True,args.cc)
