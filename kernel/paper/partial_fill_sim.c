#include <stdint.h>

/* partial fill simulator for paper risk tests */
uint32_t partial_fill_sim(uint32_t order_qty, uint32_t fill_pct) {
    if (fill_pct > 100) fill_pct = 100;
    return (order_qty * fill_pct) / 100;
}
