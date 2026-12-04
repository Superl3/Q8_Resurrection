"""Compile the actual ANNA policy patch and exact historical GPL oracle.

No firmware, registers, physical charging or device access in this test.
"""
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests/fixtures/anna_otp"
PATCH = ROOT / "kernel/anna/candidates/0007-anna-otp-v18-core.patch"
HARNESS = r"""
#include <stdio.h>
#include <stdlib.h>
#include <assert.h>
#include "anna_otp.h"
#define CONFIG_LGE_PM_CHARGING_SCENARIO_V18 1
#include "lge_charging_scenario_v18.c"
static unsigned long n;
static void check(struct anna_otp_ctx *ctx, int t, int v, int c, int max, int th)
{
    struct charging_info req = {0};
    struct charging_rsp expected = {0};
    struct anna_otp_result actual;
    req.batt_temp = t; req.batt_volt = v; req.is_charger = c;
    req.chg_current_ma = max; req.chg_current_te = th;
    lge_monitor_batt_temp(req, &expected);
    actual = anna_otp_step(ctx, t, v, c, max, th);
    if ((int)actual.state != (int)expected.state ||
        (int)actual.band != (int)determine_batt_temp_state(t) ||
        (int)actual.change != (int)expected.change_lvl ||
        actual.disable_chg != expected.disable_chg ||
        actual.force_update != expected.force_update ||
        actual.current_ma != expected.chg_current ||
        actual.pseudo_chg_ui != !!expected.pseudo_chg_ui) {
        fprintf(stderr, "mismatch n=%lu t=%d v=%d c=%d max=%d th=%d state=%d/%d current=%d/%d\n",
                n,t,v,c,max,th,actual.state,expected.state,actual.current_ma,expected.chg_current);
        exit(1);
    }
    ++n;
}
static void reset(struct anna_otp_ctx *ctx, int st, int c, int last, int pseudo)
{
    *ctx = (struct anna_otp_ctx){st, !!c, last, !!pseudo};
    charging_state = st; states_change = STS_CHE_NONE;
    change_charger = c; last_thermal_current = last; pseudo_chg_ui = pseudo;
}
int main(void)
{
    const int t[] = {INT_MIN,-102,-101,-100,-51,-50,-49,0,429,430,431,449,450,451,519,520,521,549,550,551,INT_MAX};
    const int v[] = {3999999,4000000,4000001,4400000};
    const int m[] = {100,450,500,3100};
    const int prev[] = {-1,0,450,3100};
    struct anna_otp_ctx ctx;
    unsigned int a,b,d,e,l,st,c,old,ps, i;
    for(st=0;st<4;++st) for(old=0;old<2;++old)
    for(ps=0;ps<2;++ps) for(l=0;l<4;++l)
    for(c=0;c<2;++c) for(a=0;a<sizeof(t)/sizeof(t[0]);++a)
    for(b=0;b<4;++b) for(d=0;d<4;++d) for(e=0;e<4;++e) {
        reset(&ctx, st, old, prev[l], ps);
        check(&ctx,t[a],v[b],c,m[d],m[e]);
    }
    /* Deterministic sequential replay, including charger reconnects. */
    reset(&ctx, ANNA_NORMAL, 0, 0, 0);
    unsigned int x=0xA66A;
    for(i=0;i<100000;++i) {
        x=x*1664525u+1013904223u;
        check(&ctx,t[x%21],v[(x>>8)%4],(x>>10)&1,m[(x>>12)%4],m[(x>>14)%4]);
    }
    /* Independent contexts cannot inherit another charger's stop state. */
    struct anna_otp_ctx first={0}, second={0};
    assert(anna_otp_step(&first,551,4000000,1,3100,3100).disable_chg);
    assert(!anna_otp_step(&second,250,4000000,1,3100,3100).disable_chg);
    printf("OTP_ORACLE_PASS comparisons=%lu\n",n);
}
"""

class AnnaOtp(unittest.TestCase):
    def test_v18_oracle(self):
        for name, expected in (
            ("lge_charging_scenario_v18.c","cb85b2f3401fa51f9144422c1c5764cc56a8a671"),
            ("lge_charging_scenario.h","f22a10830870a9e47a4a59a0c60fc681dd5e4627")):
            b=(FIXTURES/name).read_bytes()
            self.assertEqual(hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest(),expected)
        cc=shutil.which(os.environ.get("HOSTCC","cc"))
        self.assertIsNotNone(cc,"Host C compiler required")
        with tempfile.TemporaryDirectory() as tmp:
            tmp=Path(tmp)
            subprocess.run(["git","apply",str(PATCH)],cwd=tmp,check=True)
            inc=tmp/"include"
            (inc/"linux").mkdir(parents=True)
            (inc/"soc/qcom/lge").mkdir(parents=True)
            (inc/"linux/kernel.h").write_text(
                "#include <stdbool.h>\n#include <limits.h>\n"
                "static inline void host_log(const char *fmt, ...) {(void)fmt;}\n"
                "#define pr_info host_log\n#define pr_err host_log\n")
            (inc/"linux/string.h").write_text("#include <string.h>\n")
            shutil.copyfile(FIXTURES/"lge_charging_scenario.h",inc/"soc/qcom/lge/lge_charging_scenario.h")
            shutil.copyfile(FIXTURES/"lge_charging_scenario_v18.c",tmp/"lge_charging_scenario_v18.c")
            (tmp/"oracle.c").write_text(HARNESS)
            out=tmp/"oracle"
            subprocess.run([cc,"-std=c99","-O2","-I"+str(inc),
                "-I"+str(tmp/"drivers/power/supply/qcom"),str(tmp/"oracle.c"),"-o",str(out)],check=True)
            proc=subprocess.run([str(out)],check=True,text=True,capture_output=True)
            self.assertIn("OTP_ORACLE_PASS",proc.stdout)
            print(proc.stdout.strip())

if __name__ == "__main__":
    unittest.main()
