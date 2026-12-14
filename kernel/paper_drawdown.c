#include <stdint.h>

int paper_drawdown_check(uint64_t equity, uint64_t peak, uint64_t limit) {
    if (peak == 0) return 0;
    uint64_t dd = ((peak - equity) * 10000) / peak;
    return dd > limit ? 1 : 0;
}

uint64_t paper_update_peak(uint64_t equity, uint64_t peak) {
    return equity > peak ? equity : peak;
}
