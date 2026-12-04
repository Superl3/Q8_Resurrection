"""Synthetic fixtures only; no proprietary bytes or hardware access."""
import importlib.util
import io
from pathlib import Path
import struct
import tempfile
import unittest
import zlib

ROOT = Path(__file__).resolve().parents[1]


def load(name, rel):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


kdz = load("kdz", "tools/firmware/kdz.py")
images = load("images", "tools/boot-analysis/inspect_images.py")
gpt = load("gpt", "tools/boot-analysis/gpt.py")
dz = load("dz", "tools/firmware/dz_metadata.py")


class Offline(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def file(self, name, data):
        p = self.root / name
        p.write_bytes(data)
        return p

    def kdz_blob(self, version=2, overlap=False):
        header = bytearray(1320 if version == 2 else 1304)
        struct.pack_into("<II", header, 0, len(header),
                         0x80253134 if version == 2 else 0x50447932)
        fmt = "<256sQQ" if version == 2 else "<256sII"
        offset = len(header)
        struct.pack_into(fmt, header, 8, b"sample.dz", 3, offset)
        struct.pack_into(fmt, header, 280 if version == 2 else 272,
                         b"sample.dll", 2, offset + (1 if overlap else 3))
        return bytes(header) + b"abcde"

    def test_kdz_v1_v2_extract(self):
        for version in (1, 2):
            with self.subTest(version=version):
                with self.file(f"{version}.kdz", self.kdz_blob(version)).open("rb") as fp:
                    report = kdz.inspect(fp)
                    self.assertEqual(report["format"], f"KDZ_V{version}")
                    out = self.root / f"{version}.dz"
                    kdz.extract_dz(fp, report["dz"], out)
                    self.assertEqual(out.read_bytes(), b"abc")
                    with self.assertRaises(FileExistsError):
                        kdz.extract_dz(fp, report["dz"], out)

    def test_kdz_bad_bounds(self):
        for blob in (self.kdz_blob(overlap=True), self.kdz_blob()[:-1], b"bad"):
            with self.file("bad.kdz", blob).open("rb") as fp:
                with self.assertRaises(ValueError):
                    kdz.inspect(fp)

    def boot_blob(self):
        data = bytearray(8192)
        data[:8] = b"ANDROID!"
        struct.pack_into("<10I", data, 8, 1024, 0, 512, 0, 0, 0, 0, 2048, 9, 0)
        return data

    def test_boot_bounds_and_ambiguous_tail(self):
        data = self.boot_blob()
        detail = images.boot_header(data, len(data))
        self.assertEqual(detail["header_variant"], "UNRESOLVED")
        self.assertEqual(detail["unclassified_tail_bytes"], 2048)
        self.assertEqual(detail["signature"], "NOT_VERIFIED")
        with self.assertRaises(ValueError):
            images.boot_header(data, 5000)

    def test_elf_bounds(self):
        data = bytearray(64)
        data[:6] = b"\x7fELF\x02\x01"
        struct.pack_into("<HHIQQQIHHHHHH", data, 16, 2, 183, 1, 0, 64, 0, 0,
                         64, 56, 1, 0, 0, 0)
        with self.assertRaises(ValueError):
            images.elf_header(data, 64)
        struct.pack_into("<H", data, 56, 0)
        self.assertEqual(images.elf_header(data, 64)["machine"], 183)

    def test_inventory_missing_and_compare(self):
        self.file("4.boot.img", self.boot_blob())
        left = images.inventory(self.root, "X800L", "20j")
        self.assertEqual(left["status"], "BLOCKED")
        self.assertEqual(left["images"]["4.boot"]["capacity_bytes"], 41943040)
        right = images.inventory(self.root, "H970", "10d")
        self.assertIsNone(right["images"]["4.boot"]["capacity_bytes"])
        self.assertEqual(images.compare(left, right)["comparison"]["4.boot"]["result"], "IDENTICAL")
        self.assertEqual(images.compare(left, right)["interchangeability"], "NOT_ESTABLISHED")

    def test_sparse_refused(self):
        p = self.file("boot.img", b"\x3a\xff\x26\xed" + bytes(60))
        with self.assertRaises(ValueError):
            images.image(p, "boot", "X800L")

    def test_duplicate_image_mapping(self):
        self.file("boot.img", self.boot_blob())
        self.file("boot.bin", self.boot_blob())
        with self.assertRaises(ValueError):
            images.inventory(self.root, "X800L", "20j")

    def gpt_blob(self, sector, overlap=False):
        entries = bytearray(256)
        for index, (name, start, end) in enumerate((("boot", 10, 19), ("recovery", 18 if overlap else 20, 29))):
            off = index * 128
            entries[off:off + 16] = bytes([index + 1]) * 16
            struct.pack_into("<QQ", entries, off + 32, start, end)
            encoded = name.encode("utf-16-le")
            entries[off + 56:off + 56 + len(encoded)] = encoded
        h = bytearray(sector)
        h[:8] = b"EFI PART"
        struct.pack_into("<IIIIQQQQ", h, 8, 0x10000, 92, 0, 0, 1, 100, 3, 98)
        struct.pack_into("<QIII", h, 72, 2, 2, 128, zlib.crc32(entries))
        struct.pack_into("<I", h, 16, zlib.crc32(h[:92]))
        return bytes(sector) + h + entries

    def test_gpt_sector_and_crc(self):
        for sector in (512, 4096):
            p = self.file("gpt.bin", self.gpt_blob(sector))
            self.assertEqual(gpt.parse(p, sector)["partitions"][0]["bytes"], 10 * sector)
            blob = bytearray(p.read_bytes())
            blob[-1] ^= 1
            with self.assertRaises(ValueError):
                gpt.parse(self.file("badgpt.bin", blob), sector)

    def test_gpt_overlap(self):
        with self.assertRaises(ValueError):
            gpt.parse(self.file("gpt.bin", self.gpt_blob(512, overlap=True)), 512)

    def test_arb_metadata_not_device(self):
        result = dz.compare({"anti_rollback_ver": 0}, {"anti_rollback_ver": 1})
        self.assertEqual(result["metadata_arb_relation"], "LOWER_OLD_METADATA")
        self.assertFalse(result["downgrade_authorized"])
        self.assertEqual(dz.compare({"anti_rollback_ver": None},
                                   {"anti_rollback_ver": 0})["metadata_arb_relation"], "UNKNOWN")


if __name__ == "__main__":
    unittest.main()
