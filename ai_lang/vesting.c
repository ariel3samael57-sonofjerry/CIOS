/* testnet-only vesting schedule generator */
#include <stdint.h>

uint64_t cios_vest_linear(uint64_t total, uint64_t start, uint64_t now, uint64_t cliff, uint64_t duration) {
    if (now < start + cliff) return 0;
    if (now >= start + duration) return total;
    uint64_t elapsed = now - start - cliff;
    uint64_t vest_period = duration - cliff;
    return (total * elapsed) / vest_period;
}
