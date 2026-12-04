"""Synthetic regression tests for W3 static reviews; no stock binaries."""
import struct
import unittest
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"tools/kernel"))
from test_anna_audio_dtb import tree, u, s
from dtb_spmi_review import ARB, REG_NAMES, review, endpoint
from stock_otp_evidence import table, TABLES, inspect_boot, decompress

PMIC=ARB+"/qcom,pmi8994@2"
GPIO=PMIC+"/gpios"
PIN=GPIO+"/gpio@c100"
DAC="/soc/i2c@1000/dac@48"

def fixture(legacy):
    t=tree(link=not legacy)
    p={"compatible":s("qcom,spmi-pmic-arb"),"reg-names":s(*REG_NAMES),
       "reg":u(0x400f000,0x1000 if legacy else 0xc00,0x4400000,0x800000,
               0x4c00000,0x800000,0x5800000,0x200000,0x400a000,0x2100),
       "#address-cells":u(1 if legacy else 2),"#size-cells":u(0),
       "#interrupt-cells":u(3 if legacy else 4),"interrupts":u(0,326,0 if legacy else 4)}
    if legacy:
        p.update({"qcom,pmic-arb-channel":u(0),"qcom,pmic-arb-ee":u(0),
                  "qcom,pmic-arb-max-peripherals":u(256)})
    else:
        p.update({"qcom,channel":u(0),"qcom,ee":u(0),
                  "interrupt-names":s("periph_irq"),"qcom,reserved-chan":u(511)})
    t[ARB]=p
    t[PMIC]={"reg":u(2) if legacy else u(2,0),"#address-cells":u(1 if legacy else 2),
             "#size-cells":u(1 if legacy else 0)}
    if legacy:
        t[PMIC]["spmi-slave-container"]=""
    else:
        t[PMIC]["compatible"]=s("qcom,spmi-pmic")
    t[GPIO]={"compatible":s("qcom,qpnp-pin"),"phandle":u(10),"#gpio-cells":u(2),"gpio-controller":""}
    if legacy: t[GPIO]["spmi-dev-container"]=""
    t[PIN]={"reg":u(0xc100,0x100),"qcom,pin-num":u(2),"qcom,invert":u(0)}
    t[DAC]["dac,reset-gpio"]=u(10,2,0)
    return t

class W3Review(unittest.TestCase):
    def test_known_address_migration_not_install_approval(self):
        r=review(fixture(True),fixture(False))
        self.assertEqual(r["gpio_address_status"],"STATIC_VERIFIED")
        self.assertEqual(r["hardware_status"],"BLOCKED")
        self.assertIn("summary_irq_flags_changed",r["pending"])
        self.assertIn("reserved_channel_binding_changed",r["pending"])

    def test_gpio_offset_and_pin_electrical_mutation(self):
        for key,value in (("reg",u(0xc200,0x100)),("qcom,invert",u(1))):
            t=fixture(False);t[PIN][key]=value
            r=review(fixture(True),t)
            self.assertEqual(r["gpio_address_status"],"BLOCKED")
            self.assertIn("gpio_endpoint_changed:dac,reset-gpio",r["problems"])

    def test_wrong_pmic_sid(self):
        t=fixture(False);t[PMIC]["reg"]=u(3,0)
        self.assertEqual(review(fixture(True),t)["gpio_address_status"],"BLOCKED")

    def test_invalid_4_4_geometry(self):
        t=fixture(False);t[ARB]["#address-cells"]=u(1)
        with self.assertRaisesRegex(ValueError,"geometry"):
            review(fixture(True),t)

    def test_changed_mmio_address(self):
        t=fixture(False); v=t[ARB]["reg"]
        t[ARB]["reg"]=v[:16]+u(0x4500000)+v[24:]
        self.assertIn("resource_address_or_noncore_size_changed",review(fixture(True),t)["problems"])

    def test_unrecognized_pmic_binding(self):
        t=fixture(False);t[PMIC]["reg"]=u(2,1)
        with self.assertRaisesRegex(ValueError,"4.4 PMIC"):
            review(fixture(True),t)

    def test_stock_hash_rejection_and_table(self):
        with self.assertRaisesRegex(ValueError,"boot hash"):
            inspect_boot(b"ANDROID!"+b"\0"*4096)
        with self.assertRaisesRegex(ValueError,"legacy LZ4"):
            decompress(b"not lz4")
        t=table(TABLES["v18_kr"])
        self.assertEqual(len(t),84)
        self.assertEqual(struct.unpack_from("<iii",t,0),(-(2**31),-101,0))
        self.assertEqual(struct.unpack_from("<iii",t,72),(551,2**31-1,6))

if __name__=="__main__":
    unittest.main()
