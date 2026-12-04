# SPDX-License-Identifier: Apache-2.0
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools/audio"))
import audit
import diagnose
import port


class AudioTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.stock, self.port = Path(temp.name)/"stock", Path(temp.name)/"port"
        for path, value in ((self.stock, "synthetic-A"), (self.port, "synthetic-B")):
            path.mkdir()
            for name in audit.AUX_FILES:
                (path / name).write_text('synthetic-host-fixture-only')
            (path / audit.FILES[0]).write_text(
                '<mixer><ctl name="Es9218 Bypass" value="synthetic"/>'
                '<path name="headphones"><ctl name="Es9218 Bypass" value="synthetic"/></path>'
                '<path name="headphones-hifi-dac"><ctl name="Es9218 Bypass" value="' +
                value + '"/></path></mixer>')
            (path / audit.FILES[1]).write_text(
                '<audio_platform_info><backend_names><device name="SND_DEVICE_OUT_HEADPHONES" '
                'backend="headphones" interface="TEST_ONLY"/></backend_names></audio_platform_info>')
            (path / audit.FILES[2]).write_text(
                '<audioPolicyConfiguration><modules><module name="primary">'
                '<mixPorts><mixPort name="direct_pcm" role="source" flags="AUDIO_OUTPUT_FLAG_DIRECT">'
                '<profile format="AUDIO_FORMAT_PCM_24_BIT_PACKED" samplingRates="96000,192000" '
                'channelMasks="AUDIO_CHANNEL_OUT_STEREO"/></mixPort></mixPorts>'
                '<devicePorts><devicePort tagName="Wired Headphones" type="AUDIO_DEVICE_OUT_WIRED_HEADPHONE"/>'
                '</devicePorts><routes><route sink="Wired Headphones" sources="direct_pcm"/></routes>'
                '</module></modules></audioPolicyConfiguration>')

    def reviewed(self):
        return dict(model="LGM-X800L", firmware="X800L20j", reviewed=True,
                    kernel_mute_gain_reviewed=True, backend_routes_reviewed=True, concurrent_routes_reviewed=True,
                    evidence="SYNTHETIC_HOST_TEST_ONLY", bypass_backend="headphones",
                    bypass_interface="TEST_ONLY", bypass_path="headphones",
                    hifi_backend="headphones tert-mi2s-headphones",
                    hifi_interface="SEC_MI2S_RX", hifi_path="headphones-hifi-dac",
                    sha256={n: audit.sha(self.port/n) for n in audit.FILES + audit.AUX_FILES})

    def test_compare_does_not_leak_values(self):
        r = audit.compare(self.stock,self.port)
        self.assertEqual(r["changed_paths"], ["headphones-hifi-dac"])
        self.assertNotIn("synthetic-A",json.dumps(r))
        self.assertNotIn("synthetic-B",json.dumps(r))
        self.assertTrue(r["pcm_mapping_equal"])

    def test_review_success(self):
        self.assertIn('#define HIFI_DAC_INTERFACE "SEC_MI2S_RX"',
                      audit.make_header(self.port,self.reviewed()))

    def test_reject_unreviewed(self):
        for flag in ("reviewed","kernel_mute_gain_reviewed","backend_routes_reviewed","concurrent_routes_reviewed"):
            r = self.reviewed()
            r[flag] = False
            with self.assertRaises(ValueError):
                audit.make_header(self.port,r)

    def test_hash_mismatch(self):
        r = self.reviewed()
        r["sha256"][audit.FILES[0]] = "0"*64
        with self.assertRaises(ValueError):
            audit.make_header(self.port,r)

    def test_reject_injection(self):
        r = self.reviewed()
        r["bypass_interface"] = 'test"\n#define BAD'
        with self.assertRaises(ValueError):
            audit.make_header(self.port,r)

    def test_no_direct_wired_path(self):
        f = self.port/audit.FILES[2]
        f.write_text(f.read_text().replace('sources="direct_pcm"', 'sources="primary"'))
        with self.assertRaises(ValueError):
            audit.make_header(self.port,self.reviewed())

    def test_wrong_format(self):
        f = self.port/audit.FILES[2]
        f.write_text(f.read_text().replace("PCM_24_BIT_PACKED", "PCM_16_BIT"))
        with self.assertRaises(ValueError):
            audit.make_header(self.port,self.reviewed())

    def test_missing_or_cyclic_routes(self):
        for target in ("a","missing"):
            (self.port/audit.FILES[0]).write_text(
                '<mixer><path name="a"><path name="'+target+'"/></path></mixer>')
            with self.assertRaises(ValueError):
                audit.inventory(self.port)

    def test_s2_mixer_resampling(self):
        for request in ("off","on"):
            r=diagnose.summarize(44100,request,"inserted",[
                ("p0","format: S16_LE\nchannels: 2\nrate: 48000 (48000/1)")])
            self.assertEqual(r["nonmatching_pcm"],["p0"])
            self.assertEqual(r["physical_ess_route"],"NOT_ESTABLISHED")

    def test_s2_direct_pcm_not_readable(self):
        for rate in (96000,192000):
            r=diagnose.summarize(rate,"on","inserted",[("p"+str(i),"closed") for i in range(91)])
            self.assertEqual(r["counts"]["CLOSED"],91)
            self.assertEqual(r["matching_pcm"],[])
            self.assertEqual(r["physical_dac_clock"],"NOT_ESTABLISHED")
            self.assertEqual(r["bit_perfect"],"NOT_ESTABLISHED")

    def test_pcm_denial_not_closed(self):
        self.assertEqual(diagnose.parse_pcm("Permission denied")["state"],"UNAVAILABLE")
        self.assertEqual(diagnose.parse_pcm("garbage")["state"],"UNPARSED")

    def test_port_anchor_rejects_drift(self):
        for value in ("other","anchor anchor"):
            with self.assertRaises(ValueError):
                port.replace(value,"anchor","new")


if __name__ == "__main__":
    unittest.main()
