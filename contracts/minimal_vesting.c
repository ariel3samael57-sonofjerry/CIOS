/* paper/testnet only; no mainnet, no keys */
#include <stdint.h>

uint64_t cios_vest(uint64_t total, uint64_t start, uint64_t dur, uint64_t now) {
    if (now < start) return 0;
    if (now >= start + dur) return total;
    return total * (now - start) / dur;
}
