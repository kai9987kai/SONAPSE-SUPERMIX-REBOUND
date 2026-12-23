#ifndef REBOUND_ADAPTER_H
#define REBOUND_ADAPTER_H
#include "parallax.h"
#include "rebound.h"
PX int rb_px_step_v1(px_state *p, const px_model *m, const float x[55],
                     px_work *work, px_output *output, rb_state_v1 *guard,
                     unsigned threshold, unsigned alternate);
#endif
