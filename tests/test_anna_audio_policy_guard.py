# SPDX-License-Identifier: Apache-2.0
import importlib.util
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("policy", ROOT / "tools/anna_audio_policy.py")
policy = importlib.util.module_from_spec(spec)
spec.loader.exec_module(policy)

# Minimal synthetic parser fixture. Not an Android runtime policy.
FIXTURE = '''<audioPolicyConfiguration><modules><module name="primary">
<attachedDevices><item>Speaker</item></attachedDevices><defaultOutputDevice>Speaker</defaultOutputDevice>
<mixPorts>
<mixPort name="primary output"><profile format="AUDIO_FORMAT_PCM_16_BIT" samplingRates="48000" channelMasks="AUDIO_CHANNEL_OUT_STEREO"/></mixPort>
<mixPort name="deep_buffer"><profile format="AUDIO_FORMAT_PCM_16_BIT" samplingRates="48000" channelMasks="AUDIO_CHANNEL_OUT_STEREO"/></mixPort>
<mixPort name="direct_pcm" role="source" flags="AUDIO_OUTPUT_FLAG_DIRECT"><profile format="AUDIO_FORMAT_PCM_24_BIT_PACKED" samplingRates="96000,192000" channelMasks="AUDIO_CHANNEL_OUT_STEREO"/></mixPort>
</mixPorts><devicePorts><devicePort tagName="Wired Headphones" type="AUDIO_DEVICE_OUT_WIRED_HEADPHONE" role="sink"><profile format="AUDIO_FORMAT_PCM_24_BIT_PACKED" samplingRates="96000,192000" channelMasks="AUDIO_CHANNEL_OUT_STEREO"/></devicePort></devicePorts>
<routes><route type="mix" sink="Wired Headphones" sources="primary output,deep_buffer,direct_pcm"/><route type="mix" sink="Speaker" sources="primary output,deep_buffer"/></routes>
</module></modules></audioPolicyConfiguration>'''


class AudioPolicyTest(unittest.TestCase):
    def check(self, xml):
        policy.validate(ET.fromstring(xml))

    def test_valid(self):
        self.check(FIXTURE)

    def test_unverified_44100(self):
        with self.assertRaises(ValueError):
            self.check(FIXTURE.replace("96000,192000", "44100,96000,192000"))

    def test_wrong_format(self):
        with self.assertRaises(ValueError):
            self.check(FIXTURE.replace("AUDIO_FORMAT_PCM_24_BIT_PACKED", "AUDIO_FORMAT_PCM_8_24_BIT"))

    def test_offload_flag(self):
        with self.assertRaises(ValueError):
            self.check(FIXTURE.replace('flags="AUDIO_OUTPUT_FLAG_DIRECT"', 'flags="AUDIO_OUTPUT_FLAG_DIRECT|AUDIO_OUTPUT_FLAG_COMPRESS_OFFLOAD"'))

    def test_speaker_direct(self):
        with self.assertRaises(ValueError):
            self.check(FIXTURE.replace('sink="Speaker" sources="primary output,deep_buffer"', 'sink="Speaker" sources="primary output,deep_buffer,direct_pcm"'))

    def test_no_mixer_fallback(self):
        with self.assertRaises(ValueError):
            self.check(FIXTURE.replace('sources="primary output,deep_buffer,direct_pcm"', 'sources="direct_pcm"'))

    def test_permanently_attached(self):
        with self.assertRaises(ValueError):
            self.check(FIXTURE.replace("<item>Speaker</item>", "<item>Wired Headphones</item>"))

    def test_default_wired(self):
        with self.assertRaises(ValueError):
            self.check(FIXTURE.replace("<defaultOutputDevice>Speaker", "<defaultOutputDevice>Wired Headphones"))

    def test_missing_device_profile(self):
        with self.assertRaises(ValueError):
            self.check(FIXTURE.replace('type="AUDIO_DEVICE_OUT_WIRED_HEADPHONE"', 'type="AUDIO_DEVICE_OUT_WIRED_HEADSET"'))


if __name__ == "__main__":
    unittest.main()
