#include <stdint.h>

void paper_trade_log(uint64_t ts, const char *pair, int64_t qty, int64_t price) {
    /* paper-only metadata logger */
    if (ts == 0 || pair == 0) return;
    /* write to journal ring */
    volatile uint64_t *ring = (volatile uint64_t *)0x2000;
    ring[0] = ts;
    ring[1] = (uint64_t)pair;
    ring[2] = (uint64_t)qty;
    ring[3] = (uint64_t)price;
}
