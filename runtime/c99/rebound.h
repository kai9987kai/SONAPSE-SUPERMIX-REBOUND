#ifndef SONAPSE_REBOUND_R1_H
#define SONAPSE_REBOUND_R1_H
#include <stdint.h>

/* Separate ABI, one observation per call. No ownership of model or mapper.
   0..6 = exact LE wall/resource/pickup bitset, 7 proposal, 8 count, 9 spent. */
typedef struct { uint8_t b[10]; } rb_state_v1;
typedef char rb_state_must_be_ten_bytes[sizeof(rb_state_v1) == 10 ? 1 : -1];

enum { RB_WAIT, RB_UNKNOWN, RB_SPENT, RB_LEFT, RB_MAPPER };
void rb_reset_v1(rb_state_v1 *s);
int rb_restore_v1(rb_state_v1 *s, const uint8_t snapshot[10]);
/* obs is 220 bytes of LE f32. proposal and shadow use NSWE=0123.
   Pass alternate=1 for the timing control. Returns action + 4 * reason,
   or -1 on invalid input without mutating state. */
int rb_step_v1(rb_state_v1 *s, const uint8_t obs[220], unsigned proposal,
               unsigned shadow, unsigned threshold, unsigned alternate);
#endif
