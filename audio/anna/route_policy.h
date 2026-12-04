/* SPDX-License-Identifier: Apache-2.0 */
#ifndef ANNA_DAC_ROUTE_POLICY_H
#define ANNA_DAC_ROUTE_POLICY_H
#include <errno.h>
#include <stdbool.h>
#include <stddef.h>
#include <string.h>

/* User preference, never an assertion about a codec or clock. */
static inline int anna_dac_preference(const char *value, bool busy,
                                      bool current, bool *next)
{
    if (!value || !next) return -EINVAL;
    bool requested;
    if (strcmp(value, "on") == 0) requested = true;
    else if (strcmp(value, "off") == 0) requested = false;
    else return -EINVAL;
    if (requested != current && busy) return -EBUSY;
    *next = requested;
    return 0;
}

/* Exclusive wired headphones only; no forced gain, no combined outputs. */
static inline bool anna_dac_select(bool requested, bool exclusive_headphones,
                                   bool media_mode, bool reviewed)
{
    return requested && exclusive_headphones && media_mode && reviewed;
}
#endif
