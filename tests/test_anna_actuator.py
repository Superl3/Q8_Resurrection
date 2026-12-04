"""Host execution of the real patched policy/actuation ordering; no hardware."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
CANDIDATES = ROOT / "kernel/anna/candidates"
HARNESS = r"""
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "anna_charge_plan.h"
struct mock { char log[12]; int n; int fail; int fail_again; };
static int step(struct mock *m, char action)
{
    m->log[m->n++] = action;
    return m->n == m->fail || m->n == m->fail_again ? -EIO : 0;
}
static int hold(void *a) { return step(a, 'H'); }
static int parallel(void *a) { return step(a, 'P'); }
static int limits(void *a, const struct anna_charge_plan *p)
{ assert(p->enable && p->fcc_ma > 0 && p->float_mv > 0); return step(a, 'L'); }
static int release(void *a) { return step(a, 'R'); }
static const struct anna_charge_ops ops = {hold,parallel,limits,release};
static void tx(struct anna_charge_plan *p, bool powered, int fail, int again,
               const char *expected, int rc)
{
    struct mock m = {{0},0,fail,again};
    assert(anna_apply_charge_plan(&ops,&m,p,powered) == rc);
    assert(!strcmp(m.log,expected));
}
int main(void)
{
    struct anna_otp_ctx c = {ANNA_STOP,true,0,false};
    struct anna_fg_sample s = {250,250,3900000,4350000};
    struct anna_charge_plan p;
    /* 1240 = 3100 * 40%, from the stock board, not a new battery spec. */
#define PLAN(cn,ip,ok,th,cap,min,vol) anna_make_charge_plan(&c,&s,cn,ip,ok,th,cap,min,vol)
    p=PLAN(true,true,true,false,1240,300,4400);
    assert(p.enable && p.state==ANNA_NORMAL && p.fcc_ma==1240 && p.float_mv==4350);
    tx(&p,true,0,0,"HPLR",0);
    tx(&p,true,1,0,"HP",-EIO);
    tx(&p,true,2,0,"HP",-EIO);
    tx(&p,true,3,0,"HPLH",-EIO);
    tx(&p,true,4,0,"HPLRH",-EIO);
    tx(&p,true,4,5,"HPLRH",-EIO);
    tx(&p,false,0,0,"H",-EAGAIN);
    s.temp=451;
    p=PLAN(true,true,true,false,1240,300,4400);
    assert(p.enable && p.state==ANNA_DECCUR && p.fcc_ma==450);
    s.voltage_uv=4000001;
    p=PLAN(true,true,true,false,1240,300,4400);
    assert(!p.enable && p.state==ANNA_STOP);
    tx(&p,true,0,0,"HP",0);
    tx(&p,false,0,0,"H",0);
    s.temp=250; s.voltage_uv=3900000;
    assert(PLAN(true,true,true,false,1240,300,4400).enable);
    assert(!PLAN(true,true,false,false,1240,300,4400).enable);
    assert(!PLAN(true,false,true,false,1240,300,4400).enable);
    assert(!PLAN(true,true,true,true,1240,300,4400).enable);
    s.raw_temp=551;
    assert(!PLAN(true,true,true,false,1240,300,4400).enable);
    s.raw_temp=-101;
    assert(!PLAN(true,true,true,false,1240,300,4400).enable);
    s.raw_temp=250; s.profile_max_uv=0;
    assert(!PLAN(true,true,true,false,1240,300,4400).enable);
    s.profile_max_uv=4350000; s.voltage_uv=4350001;
    assert(!PLAN(true,true,true,false,1240,300,4400).enable);
    s.voltage_uv=3900000;
    assert(!PLAN(true,true,true,false,200,300,4400).enable);
    assert(!PLAN(false,true,true,false,1240,300,4400).enable);
    assert(PLAN(true,true,true,false,1240,300,4400).enable);
    s.temp=451;
    assert(!PLAN(true,true,true,false,1240,500,4400).enable);
    puts("ANNA_ACTUATOR_PASS");
}
"""

class AnnaActuator(unittest.TestCase):
    def test_plan_and_fault_order(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp=Path(tmp)
            inc=tmp/"drivers/power/supply/qcom"
            subprocess.run(["git","apply",str(CANDIDATES/"0007-anna-otp-v18-core.patch")],cwd=tmp,check=True)
            subprocess.run(["git","apply","--include=drivers/power/supply/qcom/anna_charge_plan.h",
                            str(CANDIDATES/"0009-anna-otp-main-actuator.patch")],cwd=tmp,check=True)
            (tmp/"test.c").write_text(HARNESS)
            out=tmp/"test"
            subprocess.run([os.environ.get("HOSTCC","cc"),"-std=c99","-Wall","-Werror","-I"+str(inc),
                            str(tmp/"test.c"),"-o",str(out)],check=True)
            result=subprocess.run([str(out)],check=True,capture_output=True,text=True)
            self.assertIn("ANNA_ACTUATOR_PASS",result.stdout)
            print(result.stdout.strip())

if __name__=="__main__":
    unittest.main()
