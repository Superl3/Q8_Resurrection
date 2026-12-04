"""Regression tests of static review, not physical power verification."""
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools/kernel"))
from test_anna_audio_dtb import tree,u,s
from dtb_power_gate import inspect_power
from dtb_power_display_review import peripherals,pinctrl

CONFIG={"CONFIG_LGE_ANNA_OTP=y","CONFIG_QPNP_SMBCHARGER=y","CONFIG_QPNP_FG=y","CONFIG_SMB1351_USB_CHARGER=y"}
def charger():
    ns=tree()
    path="/soc/charger"
    ns[path]={"compatible":s("qcom,qpnp-smbcharger"),
              "qcom,fastchg-current-ma":u(3100),"qcom,float-voltage-mv":u(4400),
              "qcom,maximum-icl-ma":u(2000),"qcom,parallel-main-chg-fcc-percent":u(40),
              "qcom,thermal-mitigation":u(1500,700,600,0),"qcom,bms-psy-name":s("bms")}
    return ns,path

class PowerDisplay(unittest.TestCase):
    def test_main_only_binding_is_not_install_approval(self):
        ns,_=charger()
        row=inspect_power(ns,CONFIG)
        self.assertEqual(row["binding_status"],"STATIC_VERIFIED")
        self.assertEqual(row["status"],"BLOCKED")
        self.assertIn("stock_full_thermal_policy_not_equivalent",row["issues"])

    def test_missing_fields_and_wrong_table(self):
        ns,p=charger()
        del ns[p]["qcom,bms-psy-name"]
        ns[p]["qcom,thermal-mitigation"]=u(1500,700,0,600)
        row=inspect_power(ns,CONFIG)
        self.assertEqual(row["binding_status"],"BLOCKED")
        self.assertIn("invalid_native_thermal_table",row["issues"])
        self.assertIn("missing:qcom,bms-psy-name",row["issues"])
        ns,p=charger()
        self.assertEqual(inspect_power(ns,CONFIG|{"CONFIG_QPNP_FG_EXTENSION=y"})["binding_status"],"BLOCKED")

    def test_peripheral_irq_identifies_tuple_without_claiming_trigger_match(self):
        ns,p=charger()
        ns[p+"/chgr@1000"]={"reg":u(4096,256),"interrupts":u(2,16,1),"interrupt-names":s("chg-error")}
        old=peripherals(ns,p,True)["chgr@1000"]
        ns[p+"/chgr@1000"]["interrupts"]=u(2,16,1,4)
        new=peripherals(ns,p,False)["chgr@1000"]
        self.assertEqual(old["irqs"],new["irqs"])
        self.assertEqual(new["flags"],{"chg-error":4})
        ns[p+"/chgr@1000"]["interrupts"]=u(2,16,1)
        with self.assertRaisesRegex(ValueError,"geometry"):
            peripherals(ns,p,False)

    def test_pinctrl_all_handles_and_actual_pin_settings(self):
        ns=tree()
        ns["/soc/test-pins"]={"phandle":u(222),"pins":s("gpio89"),"drive-strength":u(6)}
        ns["/soc/test-pins2"]={"phandle":u(223),"pins":s("gpio90"),"drive-strength":u(2)}
        old=pinctrl(ns,{"pinctrl-0":u(222,223)},"pinctrl-0")
        ns["/soc/test-pins"]["phandle"]=u(322)
        ns["/soc/test-pins2"]["phandle"]=u(323)
        self.assertEqual(old,pinctrl(ns,{"pinctrl-0":u(322,323)},"pinctrl-0"))
        ns["/soc/test-pins2"]["drive-strength"]=u(4)
        self.assertNotEqual(old,pinctrl(ns,{"pinctrl-0":u(322,323)},"pinctrl-0"))

if __name__=="__main__":
    unittest.main()
