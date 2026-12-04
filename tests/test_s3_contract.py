"""Synthetic parser checks and consistency of committed S3 metadata (not raw firmware)."""
import hashlib
import json
from pathlib import Path
import struct
import sys
import tempfile
import unittest
import zlib

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tools/firmware"), str(ROOT / "tools/boot-analysis")]
import kdz
import gpt
import boot_signature
import inspect_images
import anna_s3_check


def v3_blob(map_offset=0, map_size=0, duplicate=False):
    h = bytearray(1320)
    struct.pack_into("<II", h, 0, 1320, 0x25223824)
    h[552] = 3
    struct.pack_into("<256sQQ", h, 8, b"x.dz", 3, 1320)
    struct.pack_into("<256sQQ", h, 280, b"x.dz" if duplicate else b"x.dll", 2, 1323)
    struct.pack_into("<QI", h, 1114, map_offset, map_size)
    return bytes(h) + b"abcdeXYZ"


def gpt_header(current, alternate, entries_lba, entries, sector=4096):
    b = bytearray(sector)
    b[:8] = b"EFI PART"
    struct.pack_into("<IIIIQQQQ", b, 8, 0x10000, 92, 0, 0, current, alternate, 3, 98)
    b[56:72] = b"synthetic-guid!!"
    struct.pack_into("<QIII", b, 72, entries_lba, 1, 128, zlib.crc32(entries))
    struct.pack_into("<I", b, 16, zlib.crc32(b[:92]))
    return b


def der(tag, body):
    n = len(body)
    return bytes([tag, n]) + body if n < 128 else bytes([tag, 0x81, n]) + body


def fake_signature(target=b"/boot", length=4096):
    attrs = der(0x30, der(0x13, target) + der(2, length.to_bytes(2, "big")))
    algorithm = der(0x30, der(6, boot_signature.RSA_SHA256) + der(5, b""))
    return der(0x30, der(2, b"\x01") + der(0x30, b"") + algorithm + attrs + der(4, b"x"))


class S3(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def file(self, name, data):
        p = self.root / name
        p.write_bytes(data)
        return p

    def test_v3_extract(self):
        with self.file("x.kdz", v3_blob(1325, 3)).open("rb") as fp:
            report = kdz.inspect(fp)
            self.assertEqual(report["format"], "KDZ_V3")
            self.assertEqual(report["v3_extension"]["maps"][0]["offset"], 1325)
            out = self.root / "test.dz"
            r = kdz.extract_dz(fp, report["dz"], out)
            self.assertEqual(r["sha256"], hashlib.sha256(b"abc").hexdigest())
            self.assertEqual(out.read_bytes(), b"abc")
            self.assertEqual(report["authenticity"], "NOT_VERIFIED")

    def test_v3_out_of_bounds(self):
        with self.file("x.kdz", v3_blob(1327, 4)).open("rb") as fp:
            with self.assertRaises(ValueError):
                kdz.inspect(fp)

    def test_v3_overlap(self):
        with self.file("x.kdz", v3_blob(1321, 2)).open("rb") as fp:
            with self.assertRaises(ValueError):
                kdz.inspect(fp)

    def test_v3_duplicate_name(self):
        with self.file("x.kdz", v3_blob(duplicate=True)).open("rb") as fp:
            with self.assertRaises(ValueError):
                kdz.inspect(fp)

    def test_paired_gpt(self):
        s = 4096
        entry = bytearray(128)
        entry[:16] = bytes(range(1, 17))
        struct.pack_into("<QQ", entry, 32, 10, 19)
        entry[56:64] = "boot".encode("utf-16-le")
        p = self.file("primary.img", bytes(s) + gpt_header(1, 100, 2, entry) + entry)
        b = self.file("backup.img", entry + bytes(s-len(entry)) + gpt_header(100, 1, 99, entry))
        self.assertEqual(gpt.verify_pair(p, b, s)["backup_gpt"], "MATCH")
        damaged = bytearray(b.read_bytes())
        damaged[0] ^= 1
        b.write_bytes(damaged)
        with self.assertRaises(ValueError):
            gpt.verify_pair(p, b, s)

    def test_gpt_capacity_is_build_specific(self):
        blob = bytearray(49 * 1024**2)
        blob[:8] = b"ANDROID!"
        struct.pack_into("<10I", blob, 8, 1024, 0, 512, 0, 0, 0, 0, 4096, 0, 0)
        p = self.file("0.laf.img", blob)
        a = inspect_images.image(p, "laf", "X800L", "X800L10h")
        self.assertEqual(a["capacity_status"], "EXCEEDS")
        self.assertEqual(a["status"], "BLOCKED")
        self.assertFalse(a["install_authorized"])
        self.assertIsNone(inspect_images.image(p, "laf", "X800L", "X800L20j")["capacity_bytes"])

    def test_der_structure_only(self):
        blob = bytes(4096) + fake_signature() + b"extra" + bytes(20)
        a = boot_signature.inspect(blob, 4096, len(blob), "/boot", verify_crypto=False)
        self.assertEqual(a["embedded_key_verification"], "NOT_EXERCISED")
        self.assertEqual(a["additional_nonzero_span"], 5)
        self.assertEqual(a["oem_trust"], "NOT_VERIFIED")
        self.assertFalse(a["boot_authorized"])

    def test_der_wrong_target_length_or_truncated(self):
        for x in (fake_signature(b"/laf"), fake_signature(length=4097), fake_signature()[:-1]):
            blob = bytes(4096) + x
            with self.assertRaises(ValueError):
                boot_signature.inspect(blob, 4096, len(blob), "/boot", verify_crypto=False)

    def test_published_s3_inventory(self):
        v = json.loads((ROOT / "reports/firmware/X800L10h/inventory.json").read_text(encoding="utf-8"))
        self.assertEqual(v["metadata"]["kdz_sha256"], anna_s3_check.KDZ_SHA)
        self.assertEqual(v["metadata"]["kdz_header_version"], 3)
        self.assertEqual(len(v["gpts"]), 7)
        self.assertEqual(sum(len(x["partitions"]) for x in v["gpts"].values()), 68)
        self.assertEqual(len(v["images"]), 51)
        self.assertEqual(sum(bool(x["oversized_padding"]) for x in v["images"]), 6)
        self.assertEqual(len({x["sections"]["kernel"]["sha256"] for x in v["boot_sections"]}), 1)
        self.assertEqual(len({x["sha256"] for x in v["dtb_candidates"]}), 8)
        self.assertEqual(v["metadata"]["manufacturer_signature"], "NOT_VERIFIED")


if __name__ == "__main__":
    unittest.main()
