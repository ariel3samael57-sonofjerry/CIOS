#include <stdint.h>

typedef struct { uint64_t time; void (*cb)(void*); void* arg; } event_t;
static event_t q[16]; static int qn;

void sim_enqueue(uint64_t t, void (*cb)(void*), void* a) {
  if (qn < 16) { q[qn].time = t; q[qn].cb = cb; q[qn].arg = a; qn++; }
}

void sim_step(uint64_t steps) {
  for (uint64_t s = 0; s < steps; s++) {
    for (int i = 0; i < qn; i++) if (q[i].time == s) q[i].cb(q[i].arg);
  }
}
