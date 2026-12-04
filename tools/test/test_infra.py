import hashlib
import json
import tempfile
import unittest
import zipfile
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "diagnostics"))
from diagnose import audio, compare, failure, privacy, verify
from validate import validate_manifest, regions, private_reasons

class InfraTest(unittest.TestCase):
    def test_manifest(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "manifest.xml"
            p.write_text('<manifest><project name="a" revision="' + 'a'*40 + '"/></manifest>')
            self.assertEqual(validate_manifest(p), {"a": ("a", "a"*40)})
            p.write_text('<manifest><project name="a" revision="main"/></manifest>')
            with self.assertRaises(ValueError):
                validate_manifest(p)
    def test_regions_and_policy(self):
        self.assertIn("kernel", regions(["kernel/arch/foo.dts"]))
        self.assertIn("audio", regions(["docs/INTERFACE_CONTRACT.md"]))
        self.assertTrue(private_reasons("vendor/foo.so", b""))
        self.assertTrue(private_reasons("vendor/lge/anna/proprietary/vendor/etc/acdbdata/Headset_cal.acdb", b""))
        self.assertTrue(private_reasons("foo.txt", b"\x7fELF"))
        self.assertFalse(private_reasons("docs/STOCK_BASELINE.md", b"# safe"))
        for p in ("tools/firmware/s3_validate.py", "reports/firmware/S3-HANDOFF.md",
                  "reports/firmware/X800L10h/inventory.json", "reports/firmware/X800L20a/SHA256SUMS"):
            self.assertFalse(private_reasons(p, b"public metadata"))
        for p in ("firmware/X800L10h/config.txt", "reports/firmware/raw_logs/a.txt",
                  "reports/firmware/X800L10h/secret.xml", "tools/firmware/payload.kdz",
                  "device/lge/anna/audio/verified/mixer_paths_tasha.xml"):
            self.assertTrue(private_reasons(p, b"private"))
        self.assertTrue(private_reasons("reports/firmware/X800L10h/inventory.json", b"\x7fELF"))
    def test_s4_exact_public_reports(self):
        names = ("REPORT_SHA256SUMS", "audio-diff.json", "boot-diff.json",
                 "file-diff.json", "stock20j-and-ramdisk.json",
                 "upstream-compatibility.json", "verification.json")
        for name in names:
            path = "reports/firmware/X800L20a/" + name
            self.assertFalse(private_reasons(path, b"public metadata"))
            self.assertTrue(private_reasons(path, b"\x7fELF"))
            self.assertTrue(private_reasons(path, b"ANDROID!"))
            self.assertTrue(private_reasons(path, b"PK\x03\x04"))
            self.assertTrue(private_reasons("reports/firmware/X800L20j/" + name, b"metadata"))
        for path in ("reports/firmware/X800L20a/private.json",
                     "reports/firmware/X800L20a/raw_logs/audio-diff.json",
                     "reports/firmware/X800L20a/boot.img",
                     "reports/firmware/X800L20a/mixer_paths_tasha.xml"):
            self.assertTrue(private_reasons(path, b"private"))
    def test_archive(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "e.zip"
            content = b"sample"
            with zipfile.ZipFile(p, "w") as z:
                z.writestr("raw_logs/audio__sample.txt", content)
                z.writestr("manifest.json", json.dumps({"records": [{"log": "raw_logs/audio__sample.txt", "group": "audio", "id": "sample", "status": "VERIFIED_ON_DEVICE", "sha256": hashlib.sha256(content).hexdigest()}]}))
            sha = hashlib.sha256(p.read_bytes()).hexdigest()
            self.assertEqual(verify(p, sha)["verified_members"], 1)
            with self.assertRaises(ValueError):
                verify(p, "0"*64)
    def test_diagnostics(self):
        self.assertEqual(audio("Sample rate: 96000\nDIRECT\nclosed\n")["reported_rates_hz"], [96000])
        self.assertEqual(failure("note\nfatal error: missing\n")["line"], 2)
        self.assertEqual(privacy("email a@example.com")["matches"]["email"], 1)
        a = dict(model="anna", workload="idle", duration_s=30, screen_state="off", dac_state="off", input_rate_hz=0, ram_used_kib=100)
        self.assertEqual(compare(a, dict(a, ram_used_kib=90))["delta_custom_minus_stock"]["ram_used_kib"], -10)
        with self.assertRaises(ValueError):
            compare(a, dict(a, duration_s=60))

if __name__ == "__main__":
    unittest.main()
