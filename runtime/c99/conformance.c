/* Offline test executable. The adapter receives only a packet and binary32
   observations. Python expectations stay on this side of the API. */
#include "adapter.h"

#ifdef _WIN32
__declspec(dllimport) void * __stdcall GetStdHandle(unsigned long);
__declspec(dllimport) int __stdcall ReadFile(void *,void *,unsigned long,unsigned long *,void *);
__declspec(dllimport) void __stdcall ExitProcess(unsigned);
static int read_all(uint8_t *buf, unsigned size) {
    unsigned long n;
    unsigned total = 0;
    while (total < size) {
        if (!ReadFile(GetStdHandle((unsigned long)-10),buf+total,size-total,&n,0)) return -1;
        if (!n) return total ? -1 : 0;
        total += n;
    }
    return 1;
}
#else
#include <stdio.h>
static int read_all(uint8_t *buf, unsigned size) {
    size_t n = fread(buf,1,size,stdin);
    return n==size ? 1 : (!n && feof(stdin) ? 0 : -1);
}
#endif

static int differs(const void *p, const void *q, size_t len) {
    const uint8_t *a = p, *b = q;
    size_t i;
    for (i=0; i<len; ++i) if (a[i]!=b[i]) return 1;
    return 0;
}

static uint32_t word(const uint8_t *p) {
    return (uint32_t)p[0] | ((uint32_t)p[1]<<8) | ((uint32_t)p[2]<<16) | ((uint32_t)p[3]<<24);
}

static px_model model;
static uint8_t pico[4888], records[60*75];

static unsigned frame(px_state *p, rb_state_v1 *guard, const uint8_t *row, unsigned h,
                      unsigned enabled) {
    float x[55];
    unsigned j;
    int code, restored;
    px_state copy;
    px_work work, work2;
    px_output output, check;
    rb_state_v1 snapshot;
    for (j=0; j<55; ++j) {
        if (row[j]==0) x[j]=0.f;
        else if (row[j]==63) x[j]=1.f;
        else if (row[j]==191 && j<25) x[j]=-1.f;
        else return 1;
    }
    px_copy(&copy,p);
    if (rb_restore_v1(&snapshot,guard->b)) return 2;
    code = rb_px_step_v1(p,&model,x,&work,&output,enabled ? guard : NULL,h,enabled==2);
    if (code!=row[55]) return 3;
    if (output.action!=row[56] || output.fallback!=row[57]) return 4;
    if (output.calls!=row[58] || output.probe!=row[59] || output.active!=row[60]) return 5;
    if (output.active && (output.local_gru!=row[61] || output.donor!=row[62])) return 6;
    if (p->revoked!=row[63] || (output.known==PX_FULL)!=row[64]) return 7;
    if (differs(guard->b,row+65,10)) return 8;
    restored = rb_px_step_v1(&copy,&model,x,&work2,&check,enabled ? &snapshot : NULL,h,enabled==2);
    if (restored!=code || differs(&copy,p,sizeof(copy)) ||
        differs(&snapshot,guard,sizeof(snapshot)) || differs(&output,&check,sizeof(check))) return 9;
    return 0;
}

static unsigned verify(void) {
    uint8_t header[12], reset[8];
    px_state p;
    rb_state_v1 guard;
    uint32_t n, i, t, ticks=0;
    unsigned error;
    if (read_all(header,12)!=1 || word(header)!=UINT32_C(0x31434252)) return 10;
    n=word(header+4);
    if (!n || n>100000 || read_all(pico,sizeof(pico))!=1 || px_unpack(&model,pico,sizeof(pico))) return 11;
    for (i=0;i<n;++i) {
        if (read_all(reset,8)!=1 || reset[4]<1 || reset[4]>2 || reset[5]>2 ||
            !reset[7] || reset[7]>60 || read_all(records,75u*reset[7])!=1) return 12;
        px_init(&p,reset[4]);
        if (px_reset(&p,reset,4)<0) return 13;
        rb_reset_v1(&guard);
        for (t=0;t<reset[7];++t) {
            error = frame(&p,&guard,records+75*t,reset[6],reset[5]);
            if (error) return 100u+(60u*i+t)*10u+error;
            ++ticks;
        }
    }
    return ticks==word(header+8) && read_all(header,1)==0 ? 0u : 14u;
}

#ifdef _WIN32
void start(void);
void start(void) { ExitProcess(verify()); }
#else
int main(void) {
    unsigned code=verify();
    if (code) fprintf(stderr,"conformance error %u\n",code);
    return code ? 1 : 0;
}
#endif
