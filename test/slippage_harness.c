#include <stdint.h>

static int32_t paper_slippage(uint32_t qty, uint32_t mid, uint32_t spread_bps) {
    return (int32_t)((qty * mid * spread_bps) / 10000U);
}

int test_paper_slippage_variants(void) {
    if (paper_slippage(100, 50000, 10) != 5000) return 1;
    if (paper_slippage(0, 50000, 10) != 0) return 1;
    if (paper_slippage(100, 50000, 0) != 0) return 1;
    return 0;
}
