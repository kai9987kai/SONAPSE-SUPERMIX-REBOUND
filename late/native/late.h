#ifndef REBOUND_LATE_H
#define REBOUND_LATE_H
#include <stdint.h>

typedef struct { uint8_t b[32]; } rb_late_state;
typedef char rb_late_size_check[sizeof(rb_late_state)==32 ? 1 : -1];

/* Modes 1..4 use the oldest apparent exit. Add 4 for the timing-matched left control. */
enum { LATE_FULL_RETURN=1, LATE_CORE_RETURN, LATE_FULL_ANY, LATE_CORE_ANY, LATE_LEFT_OFFSET=4 };
enum { LATE_WAIT, LATE_UNKNOWN, LATE_SPENT, LATE_REPEAT, LATE_ABAB, LATE_SEARCH };

void rb_late_reset(rb_late_state *s);
int rb_late_restore(rb_late_state *s, const uint8_t snapshot[32], unsigned mode);
/* Exactly one observation and one base proposal. Return action + 4 * event,
   or -1 without mutating the guard if the input is invalid. */
int rb_late_step(rb_late_state *s,const uint8_t obs[220],unsigned proposal,unsigned mode);
#endif
