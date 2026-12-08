#include <stdint.h>
static inline uint64_t position_size(uint64_t equity, uint64_t risk_bps, uint64_t price) {
    uint64_t fee = (price * 10) / 10000; /* 0.1% */
    uint64_t adj = price + fee;
    return (equity * risk_bps) / (adj * 10000);
}
