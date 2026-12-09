#include <stdint.h>

uint32_t drain_pacer(uint32_t ready_pr, uint32_t cap, uint32_t dwell) {
    if (ready_pr == 0) return 0;
    uint32_t batch = (ready_pr > 8) ? 8 : ready_pr;
    if (dwell > 86400) batch += 2;
    if (batch > cap) batch = cap;
    return batch;
}

int conflict_precheck(uint32_t pr) {
    return (pr % 7 != 0);
}
