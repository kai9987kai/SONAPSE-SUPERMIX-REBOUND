/* Optional integration. Requires the separately obtained PARALLAX v1 header
   and implementation. Caller supplies one separate rb_state_v1 per receiver.
   Little-endian IEEE binary32 only, like the upstream wire contract. */
#include "parallax.h"
#include "rebound.h"

PX int rb_px_step_v1(px_state *p, const px_model *m, const float x[55],
                    px_work *work, px_output *output, rb_state_v1 *guard,
                    unsigned threshold, unsigned alternate) {
    const uint32_t one = 1;
    int a, event;
    if (sizeof(float) != 4 || *(const uint8_t *)&one != 1 || !p ||
        (p->mode != PX_BENEFIT && p->mode != PX_MAPPER)) return -10;
    if (guard && (threshold < 2 || threshold > 60 || alternate > 1 ||
                  rb_restore_v1(guard,guard->b) < 0)) return -11;
    a = px_step(p,m,x,work,output);
    if (a < 0 || !guard) return a;
    event = rb_step_v1(guard,(const uint8_t *)x,(unsigned)a,
                       (unsigned)output->fallback,threshold,alternate);
    if (event < 0) return -12;
    /* Save the factual command. Keep the unmodified proposal in output.
       Native px_state has no repeat counter. */
    p->last = (int8_t)(event & 3);
    return event;
}
