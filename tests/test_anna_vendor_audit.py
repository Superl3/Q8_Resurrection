# SPDX-License-Identifier: Apache-2.0
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "tools/anna_vendor_audit.py"
spec = importlib.util.spec_from_file_location("audit", SCRIPT)
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


class VendorAudit(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.root = self.base / "unpacked"
        self.root.mkdir()
        self.kdz = self.base / "fixture.kdz"
        self.kdz.write_bytes(b"synthetic, not a KDZ")
        self.sha = hashlib.sha256(self.kdz.read_bytes()).hexdigest()
        (self.root / "build.prop").write_text("ro.build.fingerprint=" + audit.FINGERPRINT + "\n")
        for name in audit.entries():
            dest = self.root / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            if name.endswith(".so"):
                target = "aarch64-linux-gnu" if "/lib64/" in name else "armv7a-linux-gnueabi"
                subprocess.run(["clang", "--target=" + target, "-fuse-ld=lld", "-nostdlib", "-shared",
                                "-x", "c", "-", "-o", str(dest)], input="int fixture(void){return 1;}",
                               text=True, check=True, capture_output=True)
            else:
                dest.write_text("synthetic fixture")
        self.out = self.base / "result"
        self.args = ["extract", "--kdz", str(self.kdz), "--root", str(self.root),
                     "--vendor-root", "vendor", "--build-prop", "build.prop",
                     "--out", str(self.out), "--expected-kdz-sha256", self.sha]

    def run_cmd(self, args, success=True):
        result = subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True)
        self.assertEqual(result.returncode == 0, success, result.stdout + result.stderr)
        return result

    def test_roundtrip_and_tamper(self):
        self.run_cmd(self.args)
        report = json.loads((self.out / "audit.json").read_text())
        self.assertEqual(len(report["files"]), 6)
        for record in report["files"]:
            if "elf" in record:
                self.assertEqual(record["elf"]["undefined_symbols"], [])
        verify = ["verify", "--out", str(self.out), "--expected-kdz-sha256", self.sha]
        self.run_cmd(verify)
        (self.out / audit.entries()[-1]).write_text("tamper")
        self.run_cmd(verify, False)

    def test_bad_hash(self):
        self.run_cmd(self.args[:-1] + ["0" * 64], False)
        self.assertFalse(self.out.exists())

    def test_missing_file(self):
        (self.root / audit.entries()[-1]).unlink()
        self.run_cmd(self.args, False)
        self.assertFalse(self.out.exists())

    def test_wrong_abi(self):
        (self.root / audit.entries()[0]).write_bytes((self.root / audit.entries()[1]).read_bytes())
        self.run_cmd(self.args, False)
        self.assertFalse(self.out.exists())

    def test_escape(self):
        victim = self.root / audit.entries()[-1]
        victim.unlink()
        victim.symlink_to(self.kdz)
        self.run_cmd(self.args, False)
        self.assertFalse(self.out.exists())

    def test_wrong_fingerprint(self):
        (self.root / "build.prop").write_text("ro.build.fingerprint=other\n")
        self.run_cmd(self.args, False)
        self.assertFalse(self.out.exists())

    def test_dynamic_dependency_and_undefined_symbol(self):
        for bits, target in ((32, "armv7a-linux-gnueabi"), (64, "aarch64-linux-gnu")):
            provider = self.base / f"provider{bits}.so"
            consumer = self.base / f"consumer{bits}.so"
            flags = ["clang", "--target=" + target, "-fuse-ld=lld", "-nostdlib", "-shared"]
            subprocess.run(flags + ["-Wl,-soname,libfixture.so", "-x", "c", "-", "-o", str(provider)],
                           input="int provided(void){return 2;}", text=True, check=True, capture_output=True)
            subprocess.run(flags + ["-x", "c", "-", "-x", "none", str(provider), "-o", str(consumer)],
                           input="extern int provided(void); int call(void){return provided();}",
                           text=True, check=True, capture_output=True)
            info = audit.elf(consumer, bits)
            self.assertEqual(info["needed"], ["libfixture.so"])
            self.assertEqual(info["undefined_symbols"], ["provided"])

    def test_relocatable_rejected(self):
        dest = self.root / audit.entries()[0]
        subprocess.run(["clang", "--target=armv7a-linux-gnueabi", "-c", "-x", "c", "-", "-o", str(dest)],
                       input="int fixture(void){return 1;}", text=True, check=True, capture_output=True)
        self.run_cmd(self.args, False)
        self.assertFalse(self.out.exists())

    def test_oreo_requires_pinned_kdz(self):
        self.run_cmd(self.args + ["--firmware", "X800L20a"], False)
        self.assertFalse(self.out.exists())

    def test_oreo_rejects_synthetic_kdz_even_with_real_pin(self):
        (self.root / "build.prop").write_text("ro.build.fingerprint=" + audit.OREO_FINGERPRINT + "\n")
        self.run_cmd(self.args[:-1] + [audit.OREO_KDZ_SHA256, "--firmware", "X800L20a"], False)
        self.assertFalse(self.out.exists())

    def test_oreo_seed_hash_guard(self):
        for name, sha in audit.OREO_SEED_SHA256.items():
            audit.check_seed("X800L20a", name, sha)
            with self.assertRaises(ValueError):
                audit.check_seed("X800L20a", name, "0" * 64)

    def test_cross_firmware_verify(self):
        self.run_cmd(self.args)
        self.run_cmd(["verify", "--out", str(self.out), "--firmware", "X800L20a",
                      "--expected-kdz-sha256", audit.OREO_KDZ_SHA256], False)

    def test_calibration_requires_oreo(self):
        self.run_cmd(self.args + ["--kind", "calibration"], False)
        self.assertFalse(self.out.exists())

    def test_calibration_hashes_and_seed_separation(self):
        self.assertEqual(len(audit.OREO_ACDB_SHA256), 7)
        for name, sha in audit.OREO_ACDB_SHA256.items():
            audit.check_seed("X800L20a", name, sha, "calibration")
            with self.assertRaises(ValueError):
                audit.check_seed("X800L20a", name, sha)
            with self.assertRaises(ValueError):
                audit.check_seed("X800L20a", name, "0" * 64, "calibration")

    def test_existing_output(self):
        self.out.mkdir()
        self.run_cmd(self.args, False)


if __name__ == "__main__":
    unittest.main()
