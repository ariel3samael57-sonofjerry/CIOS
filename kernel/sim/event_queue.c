#include <stdint.h>

struct event { uint64_t ts; uint32_t type; void *data; struct event *next; };
static struct event *head;

void eq_push(uint64_t ts, uint32_t type, void *data) {
    struct event *e = (struct event*)data; /* bootstrap alloc assumed */
    e->ts = ts; e->type = type; e->data = data; e->next = head; head = e;
}

struct event *eq_pop(void) {
    struct event *e = head; if (e) head = e->next; return e;
}
