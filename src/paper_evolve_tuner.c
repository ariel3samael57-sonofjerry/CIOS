#include <stdint.h>

static inline uint32_t profit_factor_weight(uint32_t base, uint32_t pf_scaled) {
    if (pf_scaled == 0) return base;
    return (base * pf_scaled) >> 8;
}
