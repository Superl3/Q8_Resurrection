# SPDX-License-Identifier: Apache-2.0
"""Host checks for C's static policy. Not Android schema or runtime tests."""
import copy
from pathlib import Path
import unittest
import subprocess
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
ANNA = ROOT / "device/lge/anna"
POLICY = ANNA / "audio/audio_policy_configuration.xml"


def validate(root):
    modules = root.findall("./modules/module[@name='primary']")
    assert len(modules) == 1, "expected one primary HAL"
    module = modules[0]
    ports = module.findall("./mixPorts/mixPort")
    direct = [p for p in ports if p.get("name") == "direct_pcm"]
    assert len(direct) == 1, "expected one direct_pcm"
    assert direct[0].get("flags") == "AUDIO_OUTPUT_FLAG_DIRECT"
    assert direct[0].get("role") == "source"
    wanted = {"name": "", "format": "AUDIO_FORMAT_PCM_24_BIT_PACKED",
              "samplingRates": "96000,192000",
              "channelMasks": "AUDIO_CHANNEL_OUT_STEREO"}
    assert [p.attrib for p in direct[0].findall("profile")] == [wanted], "DIRECT profile mismatch"
    routes = module.findall("./routes/route")
    destinations = [r.get("sink") for r in routes
                    if "direct_pcm" in r.get("sources", "").split(",")]
    assert destinations == ["Wired Headphones"], "DIRECT must be headphone-only"
    phones = module.findall("./devicePorts/devicePort[@tagName='Wired Headphones']")
    assert len(phones) == 1
    assert phones[0].get("type") == "AUDIO_DEVICE_OUT_WIRED_HEADPHONE"
    assert phones[0].get("role") == "sink"
    assert [p.attrib for p in phones[0].findall("profile") if p.get("format") == wanted["format"]] == [wanted]
    for name, flag in (("primary output", "AUDIO_OUTPUT_FLAG_PRIMARY"),
                       ("deep_buffer", "AUDIO_OUTPUT_FLAG_DEEP_BUFFER")):
        ps = [p for p in ports if p.get("name") == name]
        assert len(ps) == 1 and flag in ps[0].get("flags", "").split("|")
        assert any(p.get("format") == "AUDIO_FORMAT_PCM_16_BIT" and
                   p.get("samplingRates") == "48000" and
                   p.get("channelMasks") == "AUDIO_CHANNEL_OUT_STEREO"
                   for p in ps[0].findall("profile")), "48 kHz mixer regression"
        assert any(r.get("sink") == "Wired Headphones" and
                   name in r.get("sources", "").split(",") for r in routes)
    assert root.findall(".//{http://www.w3.org/2001/XInclude}include"), "missing common includes"


class AudioPolicyTests(unittest.TestCase):
    def setUp(self):
        self.root = ET.parse(POLICY).getroot()

    def test_policy(self):
        validate(self.root)

    def test_speaker_direct_rejected(self):
        speaker = self.root.find(".//route[@sink='Speaker']")
        speaker.set("sources", speaker.get("sources") + ",direct_pcm")
        with self.assertRaises(AssertionError):
            validate(self.root)

    def test_native_44100_not_advertised_by_direct(self):
        profile = self.root.find(".//mixPort[@name='direct_pcm']/profile")
        profile.set("samplingRates", "44100,96000,192000")
        with self.assertRaises(AssertionError):
            validate(self.root)

    def test_missing_sink_capability_rejected(self):
        sink = self.root.find(".//devicePort[@tagName='Wired Headphones']")
        sink.remove(sink.find("./profile[@format='AUDIO_FORMAT_PCM_24_BIT_PACKED']"))
        with self.assertRaises(AssertionError):
            validate(self.root)

    def test_mixer_rate_regression_rejected(self):
        profile = self.root.find(".//mixPort[@name='deep_buffer']/profile")
        profile.set("samplingRates", "44100")
        with self.assertRaises(AssertionError):
            validate(self.root)

    def test_gate_and_source_service_wiring(self):
        board = (ANNA / "BoardConfig.mk").read_text()
        product = (ANNA / "device.mk").read_text()
        audio = (ANNA / "audio/source-product.mk").read_text()
        runtime = (ANNA / "audio/product.mk").read_text()
        self.assertIn("device/lge/anna/audio/source-product.mk", runtime)
        self.assertIn("device/lge/anna/audio/source-product.mk", product)
        self.assertNotIn("PRODUCT_COPY_FILES", audio)
        self.assertNotIn("vendor/lge/anna/proprietary", audio)
        self.assertIn("config/audio-verified.mk", board)
        self.assertIn("reviewed C/D/M audio contract missing", board)
        self.assertIn("include $(DEVICE_PATH)/audio/board.mk", board)
        self.assertIn("ifneq ($(wildcard device/lge/anna/config/audio-verified.mk),)", product)
        self.assertIn("audio.primary.msm8996", audio)
        self.assertIn("audio_amplifier.lge", audio)
        self.assertIn("vendor.lge.hardware.audio.dac.control@2.0-service", audio)
        self.assertNotIn("audio.primary.msm8996.so", audio)
        self.assertNotIn("service.proprietary", audio)

    def test_real_make_development_and_release_separation(self):
        # Evaluate the tracked BoardConfig itself; do not manufacture vendor
        # inputs, approval files, or an Android build success.
        makefile = ("include device/lge/anna/BoardConfig.mk\n"
                    "check:\n"
                    "\t@echo $(TARGET_ARCH) $(TARGET_BOARD_PLATFORM) "
                    "$(BOARD_LGE_HAS_HIFI_QUAD_DAC) $(AUDIO_FEATURE_ENABLED_EXT_AMPLIFIER)\n")
        args = ["make", "--no-print-directory", "-f", "-", "check"]
        dev = subprocess.run(args + ["TARGET_PRODUCT=lineage_anna_dev"],
                             input=makefile, text=True, cwd=ROOT, capture_output=True)
        self.assertEqual(dev.returncode, 0, dev.stderr)
        self.assertEqual(dev.stdout.strip(), "arm64 msm8996 true true")
        rel = subprocess.run(args + ["TARGET_PRODUCT=lineage_anna"],
                             input=makefile, text=True, cwd=ROOT, capture_output=True)
        self.assertNotEqual(rel.returncode, 0)
        self.assertIn("reviewed A/B/D/M board contract missing", rel.stderr)


if __name__ == "__main__":
    unittest.main()
