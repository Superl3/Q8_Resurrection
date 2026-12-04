"""Synthetic regression tests. No firmware or device needed."""
import hashlib,pathlib,struct,tempfile,unittest
from s4_boot_compare import load_fdt,diff_map,selected_value
from s4_vendor_compare import elf_dynamic,audio_semantic,xml_comparison,semantic_key
from s4_upstream_compare import parse_line,githash

class S4(unittest.TestCase):
    def test_xml_whitespace(self):
        a=audio_semantic(b'<mixer><path name="dac"><ctl name="x" value="1"/></path></mixer>')
        b=audio_semantic(b'<mixer>\n<!-- comment --><path name="dac"><ctl value="1" name="x" /></path></mixer>')
        self.assertTrue(xml_comparison(a,b)["semantic_equal"])
    def test_xml_change_order(self):
        a=audio_semantic(b'<mixer><ctl name="a"/><ctl name="b"/></mixer>')
        b=audio_semantic(b'<mixer><ctl name="b"/><ctl name="a"/></mixer>')
        self.assertFalse(xml_comparison(a,b)["semantic_equal"])
    def test_xml_value(self):
        a=audio_semantic(b'<mixer><ctl name="Es9218" value="0"/></mixer>')
        b=audio_semantic(b'<mixer><ctl name="Es9218" value="1"/></mixer>')
        self.assertEqual(len(xml_comparison(a,b)["changed_nodes"]),1)
    def test_gpio_phandle_normalization(self):
        a=struct.pack(">III",7,11,0);b=struct.pack(">III",99,11,0)
        self.assertEqual(selected_value("dac,power-gpio",a,{7:"/soc/gpios"}),selected_value("dac,power-gpio",b,{99:"/soc/gpios"}))
    def test_diff(self):
        self.assertEqual(diff_map({"x":1,"y":2,"z":3},{"x":1,"y":4,"q":5}),{"same":["x"],"changed":["y"],"added":["q"],"removed":["z"]})
    def test_fdt_valid(self):
        block=struct.pack(">I",1)+bytes(4)+struct.pack(">II",2,9)
        total=56+len(block)
        data=struct.pack(">10I",0xd00dfeed,total,56,total,40,17,16,0,0,len(block))+bytes(16)+block
        self.assertEqual(load_fdt(data),{"/":{}})
        with self.assertRaises(ValueError):load_fdt(data[:-1])
    def test_elf_needed_32_and_64(self):
        for bits in (32,64):
            with self.subTest(bits=bits),tempfile.TemporaryDirectory() as d:
                path=pathlib.Path(d)/"test.so";is64=bits==64;header=64 if is64 else 52;phsz=56 if is64 else 32
                data=bytearray(1024);data[:16]=b"\x7fELF"+bytes([2 if is64 else 1,1,1])+bytes(9)
                if is64:struct.pack_into("<HHIQQQIHHHHHH",data,16,3,183,1,0,header,0,0,header,phsz,2,0,0,0)
                else:struct.pack_into("<HHIIIIIHHHHHH",data,16,3,40,1,0,header,0,0,header,phsz,2,0,0,0)
                dynfmt="<qQ" if is64 else "<iI";dyn=b"".join(struct.pack(dynfmt,*v) for v in [(1,1),(5,0x1300),(10,9),(0,0)])
                if is64:
                    struct.pack_into("<IIQQQQQQ",data,header,1,5,0,0x1000,0,1024,1024,4096)
                    struct.pack_into("<IIQQQQQQ",data,header+phsz,2,6,512,0x1200,0,len(dyn),len(dyn),8)
                else:
                    struct.pack_into("<IIIIIIII",data,header,1,0,0x1000,0,1024,1024,5,4096)
                    struct.pack_into("<IIIIIIII",data,header+phsz,2,512,0x1200,0,len(dyn),len(dyn),6,4)
                data[512:512+len(dyn)]=dyn;data[768:777]=b"\x00libx.so\x00";path.write_bytes(data)
                self.assertEqual(elf_dynamic(path)["needed"],["libx.so"])
                path.write_bytes(data[:100])
                with self.assertRaises(ValueError):elf_dynamic(path)
    def test_manifest(self):
        self.assertIsNone(parse_line("# comment"))
        r=parse_line("-system/lib/a.so:vendor/lib/a.so;DISABLE_CHECKELF|"+"a"*40)
        self.assertEqual(r["source"],"system/lib/a.so");self.assertEqual(r["destination"],"vendor/lib/a.so")
        self.assertEqual(r["flags"],["DISABLE_CHECKELF"])
        self.assertEqual(semantic_key("vendor/lib/a.so"),semantic_key("lib/a.so"))
    def test_git_blob(self):
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d)/"f";p.write_bytes(b"abc")
            self.assertEqual(githash(p),hashlib.sha1(b"blob 3\x00abc").hexdigest())
if __name__=="__main__":unittest.main()
