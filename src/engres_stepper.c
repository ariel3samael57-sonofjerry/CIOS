#include <stdint.h>
struct event { uint64_t t; void (*fn)(void); };
static struct event q[8]; static int qn;
void engres_enqueue(uint64_t t, void (*fn)(void)) {
 if (qn < 8) { q[qn].t = t; q[qn++].fn = fn; }
}
void engres_step(uint64_t now) {
 for (int i = 0; i < qn; ) {
 if (q[i].t <= now) { q[i].fn(); q[i] = q[--qn]; } else { ++i; }
 }
}
