#include <stdint.h>

static inline uint64_t vol_target_size(uint64_t equity, uint64_t realized_vol, uint64_t target_vol) {
    if (realized_vol == 0) return equity / 10;
    uint64_t scale = (target_vol * 10000) / realized_vol;
    if (scale > 20000) scale = 20000;
    return (equity * scale) / 10000;
}

int paper_risk_test_vol_target(void) {
    uint64_t eq = 100000;
    uint64_t sz = vol_target_size(eq, 2000, 1500);
    if (sz != 75000) return 0;
    sz = vol_target_size(eq, 0, 1500);
    if (sz != 10000) return 0;
    return 1;
}
