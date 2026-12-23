#ifndef REBOUND_CYCLE_H
#define REBOUND_CYCLE_H
#include <stdint.h>

/* The old guard is a separate interface. This state holds two observations
   and proposals, two counters, and one shared spend flag. */
typedef struct { uint8_t b[19]; } rb_cycle_state;
typedef char rb_cycle_state_size[sizeof(rb_cycle_state)==19 ? 1 : -1];

enum { CYCLE_WAIT, CYCLE_UNKNOWN, CYCLE_SPENT, CYCLE_REPEAT, CYCLE_ABAB };
enum { CYCLE_EITHER=1, CYCLE_ONLY=2 };

void rb_cycle_reset(rb_cycle_state *s);
int rb_cycle_restore(rb_cycle_state *s, const uint8_t snapshot[19]);
/* Return command + 4 * event or -1 without changing state. NSWE = 0,1,2,3.
   Caller supplies exactly 220 bytes, little-endian IEEE binary32. */
int rb_cycle_step(rb_cycle_state *s,const uint8_t obs[220],unsigned proposal,unsigned mode);
#endif
