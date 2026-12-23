#include "adapter_late.h"

PX int rb_px_late(px_state *p,const px_model *m,const float x[55],px_work *work,
                   px_output *result,rb_late_state *guard,unsigned mode) {
    const uint32_t one=1;
    int proposal,event;
    if(!p || !m || !x || !work || !result || !guard || sizeof(float)!=4 ||
       *(const uint8_t *)&one!=1 || (p->mode!=PX_BENEFIT && p->mode!=PX_MAPPER) ||
       (mode<1 || mode>8) || rb_late_restore(guard,guard->b,mode)<0) return -10;
    proposal=px_step(p,m,x,work,result);
    if(proposal<0) return proposal;
    event=rb_late_step(guard,(const uint8_t *)x,(unsigned)proposal,mode);
    if(event<0) return -11;
    /* The native state has no Python repeat counter. Retain the proposal in result. */
    p->last=(int8_t)(event&3);
    return event;
}
