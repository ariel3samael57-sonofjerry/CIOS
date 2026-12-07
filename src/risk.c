#include <stdint.h>

static inline uint64_t corr_adj_exposure(uint64_t base, uint64_t corr) {
    return (base * (10000 - corr)) / 10000;
}
