"""Synthetic property trees; no actual phone hardware or firmware."""
import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools/kernel"))
from dtb_audio_gate import inspect, compare_stock
from dtb_set_gate import compare_set
from dtb_power_gate import inspect_power, TABLES, THRESHOLDS, CURRENTS


def u(*v):
    return struct.pack(">" + "I" * len(v), *v).hex()


def s(*v):
    return ("\0".join(v) + "\0").encode().hex()


def tree(delta=0, link=True):
    h = lambda n: n + delta
    d = {
        "/": {"qcom,board-id": u(0x608, 0), "qcom,msm-id": u(246, 0x30001), "qcom,pmic-id": u(0x20009, 0x10013, 0, 0)},
        "/soc": {},
        "/soc/i2c@1000": {"#address-cells": u(1), "#size-cells": u(0), "compatible": s("qcom,i2c-msm-v2"), "reg": u(0x1000, 0x100)},
        "/soc/i2c@1000/dac@48": {"compatible": s("dac,es9218-codec"), "reg": u(0x48), "phandle": u(h(1)),
            "dac,reset-gpio": u(h(4), 2, 0), "dac,hph-sw": u(h(4), 3, 0),
            "dac,power-gpio": u(h(4), 4, 0), "dac,ear-dbg": u(h(4), 5, 0)},
        "/soc/sound": {"compatible": s("qcom,msm8996-asoc-snd-tasha"), "asoc-cpu-names": s("msm-dai-q6-mi2s.1"),
                       "asoc-cpu": u(h(2))},
        "/soc/cpu": {"compatible": s("qcom,msm-dai-q6-mi2s"), "phandle": u(h(2)),
                     "qcom,msm-dai-q6-mi2s-dev-id": u(1), "qcom,msm-mi2s-rx-lines": u(2),
                     "qcom,msm-mi2s-tx-lines": u(2), "pinctrl-names": s("default", "idle"),
                     "pinctrl-0": u(h(3)), "pinctrl-1": u(h(5))},
        "/soc/gpio@02000/pins-active": {"phandle": u(h(3)), "pins": s("gpio91"), "function": s("mi2s"), "drive-strength": u(8), "bias-disable": ""},
        "/soc/gpio@02000/pins-idle": {"phandle": u(h(5)), "pins": s("gpio91"), "function": s("mi2s"), "drive-strength": u(2), "bias-pull-down": ""},
        "/soc/gpio@02000": {"phandle": u(h(4)), "#gpio-cells": u(2), "gpio-controller": "", "compatible": s("qcom,msm8996-pinctrl"), "reg": u(0x2000, 0x100)},
    }
    if link:
        d["/soc/sound"]["lge,anna-es9218"] = u(h(1))
    return d


class AudioGate(unittest.TestCase):
    def test_phandle_renumbering_is_not_wiring_change(self):
        self.assertEqual(compare_stock(inspect(tree(link=False), False), inspect(tree(30))), [])

    def test_missing_link(self):
        with self.assertRaisesRegex(ValueError, "lge,anna-es9218"):
            inspect(tree(link=False))

    def test_wrong_address(self):
        t = tree()
        t["/soc/i2c@1000/dac@48"]["reg"] = u(0x49)
        with self.assertRaisesRegex(ValueError, "0x48"):
            inspect(t)

    def test_wrong_target(self):
        t = tree()
        t["/soc/sound"]["lge,anna-es9218"] = u(2)
        with self.assertRaisesRegex(ValueError, "does not resolve"):
            inspect(t)

    def test_disabled_parent(self):
        t = tree()
        t["/soc/i2c@1000"]["status"] = s("disabled")
        with self.assertRaisesRegex(ValueError, "expected one enabled"):
            inspect(t)

    def test_board_and_line_mismatch(self):
        t = tree()
        t["/"]["qcom,board-id"] = u(0x308, 0)
        t["/soc/cpu"]["qcom,msm-mi2s-rx-lines"] = u(1)
        self.assertEqual(compare_stock(inspect(tree()), inspect(t)), ["board_id", "rx_lines"])

    def test_gpio_wiring_mismatch(self):
        t = tree()
        t["/soc/i2c@1000/dac@48"]["dac,power-gpio"] = u(4, 17, 0)
        self.assertEqual(compare_stock(inspect(tree()), inspect(t)), ["gpios"])

    def test_soc_and_pmic_tuple_mismatch(self):
        for key, value, expected in (("qcom,msm-id", u(305, 0x30001), "msm_id"),
                                      ("qcom,pmic-id", u(1, 2, 3, 4), "pmic_id")):
            t = tree()
            t["/"][key] = value
            self.assertEqual(compare_stock(inspect(tree()), inspect(t)), [expected])

    def test_pin_mux_drive_bias_mismatch(self):
        for key, value in (("pins", s("gpio17")), ("function", s("gpio")),
                           ("drive-strength", u(4)), ("bias-disable", None)):
            t = tree()
            p = t["/soc/gpio@02000/pins-active"]
            if value is None:
                del p[key]
            else:
                p[key] = value
            self.assertEqual(compare_stock(inspect(tree()), inspect(t)), ["pins"])

    def test_controller_identity_mismatch(self):
        t = tree()
        t["/soc/gpio@02000"]["reg"] = u(0x3000, 0x100)
        self.assertEqual(compare_stock(inspect(tree()), inspect(t)), ["pins", "gpios"])

    def test_numeric_unit_address_spelling(self):
        t = {k.replace("@02000", "@2000"): v for k, v in tree(30).items()}
        self.assertEqual(compare_stock(inspect(tree()), inspect(t)), [])

    def test_ambiguous_tuple_rejected(self):
        t = tree()
        t["/"]["qcom,msm-id"] = u(246, 1, 305, 1)
        with self.assertRaisesRegex(ValueError, "ambiguous"):
            inspect(t)

    def test_pmic_pin_config_change(self):
        t = tree()
        t["/soc/pmic"] = {"compatible": s("qcom,spmi-pmic"), "reg": u(2, 0)}
        t["/soc/pmic/gpios"] = {"compatible": s("qcom,qpnp-pin"),
                               "phandle": u(10), "#gpio-cells": u(2), "gpio-controller": ""}
        t["/soc/pmic/gpios/gpio@c100"] = {"reg": u(0xc100, 0x100),
                                         "qcom,pin-num": u(2), "qcom,invert": u(0)}
        t["/soc/i2c@1000/dac@48"]["dac,reset-gpio"] = u(10, 2, 0)
        a = inspect(t)
        t["/soc/pmic/gpios/gpio@c100"]["qcom,invert"] = u(1)
        self.assertEqual(compare_stock(a, inspect(t)), ["gpio_pins"])

    def test_set_pairs_by_tuple_not_filename(self):
        def blob(t, sha):
            return {"nodes": t, "sha256": sha}
        a, b = tree(link=False), tree(link=False)
        b["/"]["qcom,board-id"] = u(0x308, 0)
        c, d = tree(), tree()
        c["/"]["qcom,board-id"] = u(0x308, 0)
        stocks = [("z.dtb", blob(a, "a")), ("a.dtb", blob(b, "b"))]
        candidates = [("z.dtb", blob(c, "c")), ("a.dtb", blob(d, "d"))]
        rows = compare_set(candidates, stocks, {"a", "b"})
        self.assertEqual([(r["file"], r["stock_sha256"]) for r in rows],
                         [("z.dtb", "b"), ("a.dtb", "a")])
        self.assertTrue(all(not r["differences"] for r in rows))
        with self.assertRaisesRegex(ValueError, "tuple set"):
            compare_set(candidates[:1], stocks, {"a", "b"})
        with self.assertRaisesRegex(ValueError, "duplicate tuple"):
            compare_set(candidates, stocks + stocks[:1], {"a", "b"})
        with self.assertRaisesRegex(ValueError, "pinned stock hashes"):
            compare_set(candidates, stocks, {"a", "wrong"})

    def test_power_binding_missing_policy(self):
        t = tree()
        t["/soc/charger"] = {"compatible": s("qcom,qpnp-smbcharger"),
                             "qcom,jeita-temp-hard-limit": u(0)}
        t["/soc/legacy"] = {"compatible": s("lge,charging_controller")}
        cfg = {"CONFIG_QPNP_SMBCHARGER_EXTENSION=y", "CONFIG_LGE_FIX_BATT_TEMP_READING=y"}
        result = inspect_power(t, cfg)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("legacy_policy_nodes_without_consumer", result["issues"])
        self.assertIn("jeita_hard_limit_disabled_without_ported_policy", result["issues"])
        self.assertTrue(all("missing:" + k in result["issues"] for k in TABLES + THRESHOLDS + CURRENTS))
        # Synthetic values only: exercise structural checks, not Q8 policy.
        for k in TABLES:
            t["/soc/charger"][k] = u(1, 0)
        for k in THRESHOLDS:
            t["/soc/charger"][k] = u(0)
        for k in CURRENTS:
            t["/soc/charger"][k] = u(1)
        t["/soc/charger"][TABLES[0]] = u(1, 1, 0)
        result = inspect_power(t, cfg)
        self.assertIn("inconsistent_thermal_table_lengths", result["issues"])
        self.assertIn("nonincreasing_temperature_thresholds", result["issues"])

    def test_duplicate_handle(self):
        t = tree()
        t["/soc/gpio@02000/pins-idle"]["phandle"] = u(3)
        with self.assertRaisesRegex(ValueError, "duplicate phandle"):
            inspect(t)

    def test_gpio_cell_mismatch(self):
        t = tree()
        t["/soc/i2c@1000/dac@48"]["dac,hph-sw"] = u(4, 3)
        with self.assertRaisesRegex(ValueError, "invalid GPIO"):
            inspect(t)

    def test_wrong_cpu(self):
        t = tree()
        t["/soc/cpu"]["qcom,msm-dai-q6-mi2s-dev-id"] = u(2)
        with self.assertRaisesRegex(ValueError, "not secondary"):
            inspect(t)


if __name__ == "__main__":
    unittest.main()
