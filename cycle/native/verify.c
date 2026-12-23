/* Input reader for local parity checks. Expected outputs are never arguments
   to rb_cycle_step or rb_px_cycle. NSWE command order, little endian. */
#include "receiver.h"

#ifdef _WIN32
__declspec(dllimport) void * __stdcall GetStdHandle(unsigned long);
__declspec(dllimport) int __stdcall ReadFile(void *,void *,unsigned long,unsigned long *,void *);
__declspec(dllimport) void __stdcall ExitProcess(unsigned);
static int take(uint8_t *p,unsigned size) {
    unsigned long got,read=0;
    while(read<size) {
        if(!ReadFile(GetStdHandle((unsigned long)-10),p+read,size-read,&got,0)) return -1;
        if(!got) return read ? -1 : 0;
        read+=got;
    }
    return 1;
}
#else
#include <stdio.h>
static int take(uint8_t *p,unsigned size) {
    size_t n=fread(p,1,size,stdin);
    return n==size ? 1 : (!n && feof(stdin) ? 0 : -1);
}
#endif

static uint32_t word(const uint8_t *b) {
    return (uint32_t)b[0] | ((uint32_t)b[1]<<8) | ((uint32_t)b[2]<<16) | ((uint32_t)b[3]<<24);
}

static int different(const void *a,const void *b,size_t n) {
    const uint8_t *x=a,*y=b;
    size_t i;
    for(i=0;i<n;++i) if(x[i]!=y[i]) return 1;
    return 0;
}

static px_model model;
static uint8_t checkpoint[4888],tape[84*60];

static unsigned vectors(unsigned n) {
    uint8_t row[261];
    rb_cycle_state s;
    unsigned i,j;
    for(i=0;i<n;++i) {
        int event;
        if(take(row,sizeof(row))!=1) return 22;
        for(j=0;j<19;++j) s.b[j]=row[j];
        event=rb_cycle_step(&s,row+19,row[239],row[240]);
        if((event<0 ? 255 : event)!=row[241] || different(s.b,row+242,19)) return 100+i;
    }
    return take(row,1)==0 ? 0u : 23u;
}

static unsigned frame(px_state *p,rb_cycle_state *guard,const uint8_t *row,unsigned mode) {
    float x[55];
    unsigned j;
    int event,restored;
    px_state copy;
    px_work work,fresh_work;
    px_output out,again;
    rb_cycle_state snapshot;
    for(j=0;j<55;++j) {
        if(row[j]==0) x[j]=0.f;
        else if(row[j]==63) x[j]=1.f;
        else if(row[j]==191 && j<25) x[j]=-1.f;
        else return 1;
    }
    px_copy(&copy,p);
    if(rb_cycle_restore(&snapshot,guard->b)) return 2;
    event=rb_px_cycle(p,&model,x,&work,&out,guard,mode);
    if(event!=row[55] || p->last!=(event&3)) return 3;
    if(out.action!=row[56] || out.fallback!=row[57]) return 4;
    if(out.calls!=row[58] || out.probe!=row[59] || out.active!=row[60]) return 5;
    if(out.active && (out.local_gru!=row[61] || out.donor!=row[62])) return 6;
    if(p->revoked!=row[63] || (out.known==PX_FULL)!=row[64]) return 7;
    if(different(guard->b,row+65,19)) return 8;
    restored=rb_px_cycle(&copy,&model,x,&fresh_work,&again,&snapshot,mode);
    if(restored!=event || different(p,&copy,sizeof(copy)) || different(guard,&snapshot,19) ||
       different(&out,&again,sizeof(out))) return 9;
    return 0;
}

static unsigned verify(void) {
    uint8_t header[12],reset[8];
    unsigned i,t,n,error,ticks=0;
    px_state p;
    rb_cycle_state s;
    if(take(header,12)!=1) return 10;
    n=word(header+4);
    if(!n || n>100000) return 11;
    if(word(header)==UINT32_C(0x39314741)) return vectors(n); /* AG19 */
    if(word(header)!=UINT32_C(0x32434252) || take(checkpoint,sizeof(checkpoint))!=1 ||
       px_unpack(&model,checkpoint,sizeof(checkpoint))) return 12; /* RBC2 */
    for(i=0;i<n;++i) {
        if(take(reset,8)!=1 || reset[4]<1 || reset[4]>2 || reset[5]<1 || reset[5]>2 ||
           reset[6]!=4 || !reset[7] || reset[7]>60 || take(tape,84u*reset[7])!=1) return 13;
        px_init(&p,reset[4]);
        if(px_reset(&p,reset,4)<0) return 14;
        rb_cycle_reset(&s);
        for(t=0;t<reset[7];++t) {
            error=frame(&p,&s,tape+84*t,reset[5]);
            if(error) return 100u+(60u*i+t)*10u+error;
            ++ticks;
        }
    }
    return ticks==word(header+8) && take(header,1)==0 ? 0u : 15u;
}

#ifdef _WIN32
void start(void);
void start(void) { ExitProcess(verify()); }
#else
int main(void) {
    unsigned code=verify();
    if(code) fprintf(stderr,"verification error %u\n",code);
    return code ? 1 : 0;
}
#endif
