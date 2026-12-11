#include <stdint.h>

static inline uint32_t pf_weight(uint32_t profit, uint32_t factor) {
    return (profit * factor) >> 8;
}

uint32_t fitness_pf(uint32_t base, uint32_t pf) {
    return pf_weight(base, pf > 100 ? 120 : 80);
}
