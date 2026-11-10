#include "include/eventfd.h"
#include "include/fd.h"
#include "include/kernel.h"

/* Phase AL: multi-subscriber eventfd via sequence number */
static volatile uint32_t event_seq;

void eventfd_init(void) { event_seq = 1; }
void eventfd_signal(void) { event_seq++; }
int  eventfd_pending(void) { return event_seq > 1; }

/* Per-fd last-seen is stored in the fd's offset field by fd.c */
uint32_t eventfd_seq(void) { return event_seq; }

int eventfd_read(void) {
    /* legacy single-consumer: just report and bump */
    uint32_t s = event_seq;
    return (int)s;
}
