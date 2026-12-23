#ifndef REBOUND_CYCLE_RECEIVER_H
#define REBOUND_CYCLE_RECEIVER_H
#include "parallax.h"
#include "cycle.h"
PX int rb_px_cycle(px_state *p,const px_model *m,const float x[55],px_work *work,
                   px_output *result,rb_cycle_state *guard,unsigned mode);
#endif
