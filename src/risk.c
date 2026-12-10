#include <stdbool.h>

bool cios_risk_check_max_leverage(long leverage, bool is_paper) {
    if (!is_paper) return false;
    return leverage > 0 && leverage <= 20;
}
#include <stdint.h>

static inline uint64_t corr_adj_exposure(uint64_t base, uint64_t corr) {
    return (base * (10000 - corr)) / 10000;
}
