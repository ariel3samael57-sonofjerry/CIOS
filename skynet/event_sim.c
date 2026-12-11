#include <stdbool.h>

typedef struct { int type; void *data; } event_t;

static event_t queue[16];
static int head, tail;

void sim_post(event_t e) { queue[tail++ % 16] = e; }
bool sim_step(void) {
  if (head == tail) return false;
  event_t e = queue[head++ % 16];
  (void)e; return true;
}
