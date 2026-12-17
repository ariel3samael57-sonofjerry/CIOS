#include <stdint.h>

struct event { uint32_t type; uint64_t data; };
static struct event q[16];
static int head, tail;

void eq_push(uint32_t t, uint64_t d) {
    q[tail].type = t; q[tail].data = d;
    tail = (tail + 1) & 15;
}

int eq_pop(struct event *e) {
    if (head == tail) return 0;
    *e = q[head]; head = (head + 1) & 15; return 1;
}
