#include "late.h"
#include "cycle.h"

/* Partial permutations in length then lexicographic order. Oldest occupies
   the low two bits. Rank zero denotes a vacant record, including for key zero. */
static const uint8_t orders[65]={
    0,0,1,2,3,4,8,12,1,9,13,2,6,14,3,7,11,
    36,52,24,56,28,44,33,49,9,57,13,45,18,50,6,54,14,30,19,35,7,39,11,27,
    228,180,216,120,156,108,225,177,201,57,141,45,210,114,198,54,78,30,147,99,135,39,75,27
};
static const uint8_t positions[4]={7,17,11,13};

static unsigned length(unsigned rank) {
    return rank>40 ? 4U : rank>16 ? 3U : rank>4 ? 2U : rank ? 1U : 0U;
}

static unsigned issue(unsigned rank,unsigned cmd) {
    unsigned i,a,count=0,out=0,start,end;
    for(i=0;i<length(rank);++i) {
        a=((unsigned)orders[rank]>>(2*i))&3U;
        if(a!=cmd) {
            out|=a<<(2*count);
            ++count;
        }
    }
    out|=cmd<<(2*count);
    start=count==0 ? 1U : count==1 ? 5U : count==2 ? 17U : 41U;
    end=count==0 ? 4U : count==1 ? 16U : count==2 ? 40U : 64U;
    for(i=start;i<=end;++i) if(orders[i]==out) return i;
    return 0;
}

static uint32_t load_word(const uint8_t *p,unsigned size) {
    uint32_t x=0;
    unsigned i;
    for(i=0;i<size;++i) x|=(uint32_t)p[i]<<(8*i);
    return x;
}

static uint32_t project(uint32_t walls,unsigned core) {
    if(!core) return walls&UINT32_C(0x1ffffff);
    return ((walls>>6)&7U)|(((walls>>11)&7U)<<3)|(((walls>>16)&7U)<<6);
}

static int junction(uint32_t key,unsigned core) {
    uint32_t m=key&project(UINT32_C(0x22880),core);
    return !(m&(m-1U));
}

static unsigned tag(unsigned mode) {
    return (((mode-1)%4+1)<<3)|(mode>4 ? 64U : 0U);
}

static int valid(const uint8_t *b,unsigned mode) {
    rb_cycle_state prev;
    unsigned i,j,empty=1,vacant=0;
    unsigned core=!(mode&1U),step=core ? 2U : 4U,width=core ? 9U : 25U;
    uint32_t mask=(UINT32_C(1)<<width)-1U;
    if(!b || mode<1 || mode>8 || rb_cycle_restore(&prev,b)<0) return 0;
    for(i=0;i<32;++i) if(b[i]) empty=0;
    if(empty) return 1;
    if((b[19]&248U)!=tag(mode) || (b[19]&7U)>5) return 0;
    for(i=20;i<32;i+=step) {
        uint32_t word=load_word(b+i,step);
        if(!word) { vacant=1; continue; }
        if(!b[8] || vacant || !(word>>width) || (word>>width)>64 || !junction(word&mask,core)) return 0;
        for(j=20;j<i;j+=step) if(!((load_word(b+j,step)^word)&mask)) return 0;
    }
    return 1;
}

static unsigned choose(uint32_t walls,unsigned rank,unsigned proposal,unsigned previous,unsigned fixed) {
    unsigned i,d,tried=0,old=4,fresh=4;
    unsigned left=proposal<2 ? 2U+proposal : 3U-proposal;
    if(fixed) return left;
    for(i=0;i<length(rank);++i) {
        d=((unsigned)orders[rank]>>(2*i))&3U;
        tried|=1U<<d;
        if(old==4 && d!=proposal && !(walls&(1U<<positions[d]))) old=d;
    }
    for(i=0;i<3;++i) {
        d=i==0 ? left : i==1 ? (left^1U) : (proposal^1U);
        if((walls&(1U<<positions[d])) || (tried&(1U<<d))) continue;
        if(d!=(previous^1U)) return d;
        fresh=d;
    }
    return fresh<4 ? fresh : old;
}

void rb_late_reset(rb_late_state *s) {
    unsigned i;
    if(s) for(i=0;i<32;++i) s->b[i]=0;
}

int rb_late_restore(rb_late_state *s,const uint8_t snapshot[32],unsigned mode) {
    unsigned i;
    if(!s || !valid(snapshot,mode)) return -1;
    for(i=0;i<32;++i) s->b[i]=snapshot[i];
    return 0;
}

int rb_late_step(rb_late_state *s,const uint8_t obs[220],unsigned proposal,unsigned mode) {
    unsigned i,reason,action,pickups,core,step,width;
    rb_cycle_state prev;
    rb_late_state next;
    uint32_t walls,key,mask;
    int code;
    if(!s || !obs || proposal>3 || !valid(s->b,mode)) return -1;
    if(rb_cycle_restore(&prev,s->b)<0) return -1;
    code=rb_cycle_step(&prev,obs,proposal,CYCLE_EITHER);
    if(code<0) return -1;
    action=(unsigned)code&3U;
    reason=(unsigned)code>>2;
    pickups=(s->b[19]&7U)+(obs[219]==63 ? 1U : 0U);
    next=*s;
    for(i=0;i<19;++i) next.b[i]=prev.b[i];
    next.b[19]=(uint8_t)(tag(mode)|(pickups<5 ? pickups : 5U));
    core=!(mode&1U);
    step=core ? 2U : 4U;
    width=core ? 9U : 25U;
    mask=(UINT32_C(1)<<width)-1U;
    walls=project(load_word(next.b,4),0);
    key=project(walls,core);
    if(reason==LATE_UNKNOWN) {
        for(i=20;i<32;++i) next.b[i]=0;
    } else if(junction(key,core)) {
        unsigned rank=0,slot=32-step;
        uint32_t word=0;
        for(i=20;i<32;i+=step) {
            word=load_word(next.b+i,step);
            if(word && (word&mask)==key) { rank=word>>width; slot=i; break; }
        }
        if(reason==LATE_WAIT && pickups==4 && rank &&
           !((next.b[3]&254U)|next.b[4]|next.b[5]|(next.b[6]&3U)) &&
           key!=project(load_word(s->b,4),core)) {
            unsigned previous=4,match=0;
            for(i=0;i<4;++i) if(obs[203+4*i]==63) previous=i;
            for(i=0;i<length(rank);++i)
                if((((unsigned)orders[rank]>>(2*i))&3U)==proposal) match=1;
            if(((mode-1)&2U) || match) {
                action=choose(walls,rank,proposal,previous,mode>4);
                if(action>3 || action==proposal) return -1;
                reason=LATE_SEARCH;
                next.b[9]=1;
            }
        }
        rank=issue(rank,action);
        if(!rank) return -1;
        word=key|((uint32_t)rank<<width);
        for(i=slot+step;i>20+step;--i) next.b[i-1]=next.b[i-1-step];
        for(i=0;i<step;++i) next.b[20+i]=(uint8_t)(word>>(8*i));
    }
    *s=next;
    return (int)(action+4*reason);
}
