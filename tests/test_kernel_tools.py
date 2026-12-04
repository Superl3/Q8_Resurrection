"""Synthetic fixtures only, never a hardware or kernel build test."""
import importlib.util
import struct
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
def module(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "tools" / "kernel" / (name + ".py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m

fdt = module("dtb_diff")
cfg = module("config_diff")
def fixture(value=b"test\0"):
    def u(*v):
        return struct.pack(">" + "I"*len(v), *v)
    def pad(b):
        return b + b"\0"*((-len(b)) % 4)
    st = u(1) + b"\0"*4 + u(3,len(value),0) + pad(value) + u(2,9)
    strings = b"model\0"
    return u(0xd00dfeed, 56+len(st)+len(strings),56,56+len(st),40,17,16,0,len(strings),len(st)) + b"\0"*16 + st + strings

class TestFdt(unittest.TestCase):
    def test_parse_diff(self):
        a, b = fixture(), fixture(b"other\0")
        self.assertEqual(fdt.parse(a)[1]["/"]["model"], "7465737400")
        self.assertIn("model", fdt.diff(fdt.parse(a)[1],fdt.parse(b)[1])["/"])
    def test_scan_and_reject(self):
        a = fixture()
        self.assertEqual([m["offset"] for m in fdt.scan(b"junk"+a+b"\0"+a)], [4,5+len(a)])
        self.assertEqual(fdt.scan(a[:-1]), [])
        with self.assertRaises(ValueError):
            fdt.parse(a[:32])
    def test_bounds(self):
        a = bytearray(fixture())
        struct.pack_into(">I",a,12,0xffffffff)
        with self.assertRaises(ValueError):
            fdt.parse(bytes(a))

class TestConfig(unittest.TestCase):
    def test_parser(self):
        with tempfile.TemporaryDirectory() as t:
            p = Path(t)/"cfg"
            p.write_text('CONFIG_FOO=y # comment\n# CONFIG_BAR is not set\nCONFIG_STR="a # b"\n')
            self.assertEqual(cfg.read_config(p), {"CONFIG_FOO":"y","CONFIG_BAR":"n","CONFIG_STR":'"a # b"'})
            p.write_text("CONFIG_FOO=y\nCONFIG_FOO=m\n")
            with self.assertRaises(ValueError):
                cfg.read_config(p)
    def test_gate(self):
        good = {"CONFIG_ARCH_MSM8996":"y","CONFIG_MACH_LGE":"y","CONFIG_MACH_MSM8996_ANNA":"y"}
        self.assertEqual(cfg.gate(good,{},True),[])
        self.assertTrue(cfg.gate(dict(good, CONFIG_MACH_MSM8996_ELSA="y"),{},True))
        self.assertTrue(cfg.gate(good,{"CONFIG_MISSING":"y"}))
        self.assertEqual(cfg.compare({"CONFIG_FOO":"y"},{"CONFIG_FOO":"n"})["CONFIG_FOO"]["after"],"n")

if __name__ == "__main__":
    unittest.main()
