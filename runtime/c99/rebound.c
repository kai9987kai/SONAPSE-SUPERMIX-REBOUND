#include "rebound.h"

void rb_reset_v1(rb_state_v1 *s) {
    unsigned i;
    if (s) for (i = 0; i < 10; ++i) s->b[i] = 0;
}

static int valid(const uint8_t *b) {
    unsigned i;
    if (!b || b[6] > 7 || b[7] > 3 || b[8] > 60 || b[9] > 1) return 0;
    if (!b[8]) for (i = 0; i < 8; ++i) if (b[i]) return 0;
    return 1;
}

int rb_restore_v1(rb_state_v1 *s, const uint8_t snapshot[10]) {
    unsigned i;
    if (!s || !valid(snapshot)) return -1;
    for (i = 0; i < 10; ++i) s->b[i] = snapshot[i];
    return 0;
}

int rb_step_v1(rb_state_v1 *s, const uint8_t obs[220], unsigned proposal,
               unsigned shadow, unsigned threshold, unsigned alternate) {
    unsigned i, onehot = 0, unknown = 0, same, run, spent;
    uint8_t patch[7] = {0};
    if (!s || !obs || !valid(s->b) || proposal > 3 || shadow > 3 ||
        threshold < 2 || threshold > 60 || alternate > 1) return -1;
    for (i = 0; i < 55; ++i) {
        const uint8_t *p = obs + 4*i;
        const uint32_t x = (uint32_t)p[0] | ((uint32_t)p[1] << 8) |
                           ((uint32_t)p[2] << 16) | ((uint32_t)p[3] << 24);
        if ((x & 0x7fffffffU) == 0) continue; /* both signed zeros */
        if (x == 0xbf800000U && i < 25) {
            unknown = 1;
        } else if (x == 0x3f800000U) {
            if (i >= 50 && i < 54) {
                if (++onehot > 1) return -1;
            } else {
                const unsigned j = i == 54 ? 50 : i;
                patch[j/8] |= (uint8_t)(1U << (j%8));
            }
        } else return -1;
    }
    spent = s->b[9];
    if (unknown) {
        rb_reset_v1(s);
        s->b[9] = (uint8_t)spent;
        return (int)proposal + 4*RB_UNKNOWN;
    }
    same = s->b[7] == proposal;
    for (i = 0; i < 7; ++i) {
        if (patch[i] != s->b[i]) same = 0;
        s->b[i] = patch[i];
    }
    run = same ? (unsigned)s->b[8] + 1U : 1U;
    s->b[7] = (uint8_t)proposal;
    s->b[8] = (uint8_t)(run > 60 ? 60 : run);
    if (spent) return (int)proposal + 4*RB_SPENT;
    if (run < threshold) return (int)proposal + 4*RB_WAIT;
    s->b[9] = 1;
    if (alternate || shadow == proposal) {
        /* NSWE left is 2,3,1,0. */
        return (int)(proposal < 2 ? 2U + proposal : 3U - proposal) + 4*RB_LEFT;
    }
    return (int)shadow + 4*RB_MAPPER;
}
