/* SPDX-License-Identifier: Apache-2.0 */
#include "route_policy.h"
#include <assert.h>
#include <stdio.h>

int main(void)
{
    bool next = false;
    assert(anna_dac_preference("on", false, false, &next) == 0 && next);
    assert(anna_dac_preference("off", true, true, &next) == -EBUSY && next);
    assert(anna_dac_preference("on", true, true, &next) == 0 && next);
    assert(anna_dac_preference("off", false, true, &next) == 0 && !next);
    assert(anna_dac_preference("onXYZ", false, false, &next) == -EINVAL);
    assert(anna_dac_preference("", false, false, &next) == -EINVAL);
    assert(anna_dac_preference(NULL, false, false, &next) == -EINVAL);
    assert(anna_dac_preference("on", false, false, NULL) == -EINVAL);
    for (int i = 0; i < 16; ++i)
        assert(anna_dac_select(i & 1, i & 2, i & 4, i & 8) == (i == 15));
    puts("anna DAC preference/route policy: PASS (host only)");
    return 0;
}
