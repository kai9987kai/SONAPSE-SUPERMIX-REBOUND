#include "cycle.h"
#include "rebound.h"

static unsigned equal(const uint8_t *x,const uint8_t *y,unsigned n) {
    unsigned i;
    for(i=0;i<n;++i) if(x[i]!=y[i]) return 0;
    return 1;
}

static int admissible(const uint8_t *b) {
    unsigned i;
    if(!b || b[6]>7 || b[7]>3 || b[8]>60 || b[9]>1 ||
       b[16]>7 || b[17]>3 || b[18]>4) return 0;
    if(!b[8]) {
        for(i=0;i<19;++i) if(i!=9 && b[i]) return 0;
        return 1;
    }
    if(((b[6]&4)!=0)!=(b[18]==0)) return 0;
    if(b[8]>1 && !equal(b,b+10,8)) return 0;
    if(b[18]>=2 && ((b[16]&4) || equal(b,b+10,7) || b[7]==b[17])) return 0;
    return 1;
}

void rb_cycle_reset(rb_cycle_state *s) {
    unsigned i;
    if(s) for(i=0;i<19;++i) s->b[i]=0;
}

int rb_cycle_restore(rb_cycle_state *s,const uint8_t snapshot[19]) {
    unsigned i;
    if(!s || !admissible(snapshot)) return -1;
    for(i=0;i<19;++i) s->b[i]=snapshot[i];
    return 0;
}

int rb_cycle_step(rb_cycle_state *s,const uint8_t obs[220],unsigned proposal,unsigned mode) {
    unsigned i,spent,count,reason,issued;
    int baseline;
    rb_state_v1 flat;
    if(!s || !obs || !admissible(s->b) || proposal>3 ||
       (mode!=CYCLE_EITHER && mode!=CYCLE_ONLY)) return -1;
    if(rb_restore_v1(&flat,s->b)<0) return -1;
    /* Share the canonical decoder and exact run count with RC1. This
       temporary state never issues a second action or persists a second bit. */
    baseline=rb_step_v1(&flat,obs,proposal,proposal,4,1);
    if(baseline<0) return -1;
    spent=s->b[9];
    if(baseline/4==RB_UNKNOWN) {
        rb_cycle_reset(s);
        s->b[9]=(uint8_t)spent;
        return (int)proposal+4*CYCLE_UNKNOWN;
    }
    if(flat.b[6]&4) count=0;
    else if(!s->b[18] || equal(s->b,flat.b,7) || s->b[7]==proposal) count=1;
    else if(s->b[18]>=2 && equal(s->b+10,flat.b,8))
        count=s->b[18]<4 ? (unsigned)s->b[18]+1U : 4U;
    else count=2;
    reason=spent ? CYCLE_SPENT : CYCLE_WAIT;
    issued=proposal;
    if(!spent) {
        if(count==4) reason=CYCLE_ABAB;
        else if(mode==CYCLE_EITHER && flat.b[8]>=4) reason=CYCLE_REPEAT;
        if(reason==CYCLE_ABAB || reason==CYCLE_REPEAT) {
            spent=1;
            issued=proposal<2 ? 2U+proposal : 3U-proposal;
        }
    }
    for(i=0;i<8;++i) s->b[10+i]=s->b[i];
    for(i=0;i<9;++i) s->b[i]=flat.b[i];
    s->b[9]=(uint8_t)spent;
    s->b[18]=(uint8_t)count;
    return (int)(issued+4U*reason);
}
