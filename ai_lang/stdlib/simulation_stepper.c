#include <stddef.h>
typedef struct { void* data; } event_t;
typedef struct { event_t* q; size_t head, tail, cap; } evq_t;
static int evq_push(evq_t* q, event_t e) {
  if ((q->tail + 1) % q->cap == q->head) return -1;
  q->q[q->tail] = e; q->tail = (q->tail + 1) % q->cap; return 0;
}
/* Renamed from sim_step (job #3418): the canonical sim_step is the
 * N-body stepper in sim/stepper.c (void sim_step(sim_t*)). This
 * event-queue step keeps its own name. */
int evq_sim_step(evq_t* q) {
  if (q->head == q->tail) return 0;
  event_t e = q->q[q->head]; q->head = (q->head + 1) % q->cap;
  (void)e; return 1;
}
