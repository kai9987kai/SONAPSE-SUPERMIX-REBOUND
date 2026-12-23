#ifndef REBOUND_LATE_RECEIVER_H
#define REBOUND_LATE_RECEIVER_H
#include "parallax.h"
#include "late.h"
PX int rb_px_late(px_state *p,const px_model *m,const float x[55],px_work *work,
                   px_output *result,rb_late_state *guard,unsigned mode);
#endif
