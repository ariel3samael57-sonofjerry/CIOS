#include <stdint.h>

void paper_kraken_synth_orderbook(uint64_t *bids, uint64_t *asks, size_t n) {
    for (size_t i = 0; i < n; i++) {
        bids[i] = 100000 + (i * 10);
        asks[i] = 100010 + (i * 10);
    }
}
