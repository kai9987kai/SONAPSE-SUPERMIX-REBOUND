/* Stream Python-generated test records. The Windows entry point avoids a
   cross-architecture CRT dependency. The guard itself only needs ISO C99. */
#include "rebound.h"
#ifdef _WIN32
__declspec(dllimport) void * __stdcall GetStdHandle(unsigned long);
__declspec(dllimport) int __stdcall ReadFile(void *,void *,unsigned long,unsigned long *,void *);
__declspec(dllimport) void __stdcall ExitProcess(unsigned);
static int read_test(uint8_t *buf, unsigned size) {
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
static int read_test(uint8_t *buf, unsigned size) {
    size_t n = fread(buf,1,size,stdin);
    return n==size ? 1 : (!n && feof(stdin) ? 0 : -1);
}
#endif

static unsigned check(void) {
    rb_state_v1 state, copy;
    uint8_t data[245];
    unsigned i, n = 0;
    int rc, got;
    rb_reset_v1(&state);
    while ((rc = read_test(data,245)) == 1) {
        if (rb_restore_v1(&state,data)) return 11;
        got = rb_step_v1(&state,data+10,data[230],data[231],data[232],data[233]);
        if (got != (data[234] == 255 ? -1 : (int)data[234])) return 12;
        if (rb_restore_v1(&copy,state.b)) return 13;
        for (i=0;i<10;++i) if (copy.b[i] != data[235+i]) return 14;
        ++n;
    }
    if (rc != 0 || !n) return 15;
    state.b[9] = 9;
    if (!rb_restore_v1(&copy,state.b)) return 16;
    return 0;
}
#ifdef _WIN32
void start(void);
void start(void) { ExitProcess(check()); }
#else
int main(void) { return (int)check(); }
#endif
