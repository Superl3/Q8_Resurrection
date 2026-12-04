"""Synthetic FDT structure tests; not X800L DTBs."""
import importlib.util
from pathlib import Path
import struct
import unittest

spec = importlib.util.spec_from_file_location("scan_dtb", Path(__file__).resolve().parents[1] / "tools/boot-analysis/scan_dtb.py")
dtb = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dtb)


def u32(*n):
    return struct.pack(">" + "I" * len(n), *n)


def pad(data):
    return data + b"\0" * (-len(data) % 4)


def fixture(address_cells=True):
    names = b"compatible\0reg\0#address-cells\0qcom,board-id\0"
    def node(name):
        return u32(1) + pad(name.encode() + b"\0")
    def prop(name, data):
        return u32(3, len(data), names.index(name.encode() + b"\0")) + pad(data)
    tree = node("") + prop("compatible", b"qcom,synthetic\0")
    tree += prop("qcom,board-id", u32(1, 2))
    tree += node("i2c@1234")
    if address_cells:
        tree += prop("#address-cells", u32(1))
    tree += node("codec@48") + prop("compatible", b"ess,es9218\0") + prop("reg", u32(0x48))
    tree += u32(2, 2, 2, 9)
    return u32(0xd00dfeed, 56 + len(tree) + len(names), 56, 56 + len(tree),
               40, 17, 16, 0, len(names), len(tree)) + b"\0" * 16 + tree + names


class TestFDT(unittest.TestCase):
    def test_candidate_and_address(self):
        blob = fixture()
        result = dtb.scan(b"abc" + blob + b"tail" + blob)
        self.assertEqual(len(result["candidates"]), 2)
        self.assertEqual(result["candidates"][0]["offset"], 3)
        self.assertEqual(result["candidates"][0]["root"]["qcom,board-id"], [1, 2])
        node = result["candidates"][0]["es9218_nodes"][0]
        self.assertEqual(node["path"], "/i2c@1234/codec@48")
        self.assertTrue(node["address_0x48_candidate"])
        self.assertIsNone(result["selected_dtb"])

    def test_unknown_parent_cell_count(self):
        self.assertIsNone(dtb.parse(fixture(False))["es9218_nodes"][0]["address_0x48_candidate"])

    def test_malformed_candidate(self):
        blob = bytearray(fixture())
        struct.pack_into(">I", blob, 12, 41)
        result = dtb.scan(bytes(blob) + fixture())
        self.assertEqual(result["rejected_magic_hits"], 1)
        self.assertEqual(len(result["candidates"]), 1)

    def test_bad_token_and_truncation(self):
        blob = bytearray(fixture())
        struct.pack_into(">I", blob, 56, 77)
        self.assertEqual(dtb.scan(blob)["status"], "BLOCKED")
        self.assertEqual(dtb.scan(fixture()[:-1])["status"], "BLOCKED")

    def test_reservation_terminator_required(self):
        blob = bytearray(fixture())
        blob[40] = 1
        self.assertEqual(dtb.scan(blob)["status"], "BLOCKED")

    def test_magic_is_not_proof(self):
        self.assertEqual(dtb.scan(b"prefix" + dtb.MAGIC)["status"], "BLOCKED")


if __name__ == "__main__":
    unittest.main()
