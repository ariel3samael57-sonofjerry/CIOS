#include <stdint.h>

uint64_t kraken_sim_slippage(uint64_t depth, uint64_t size) {
    if (size > depth) return size - depth;
    return 0;
}
void paper_kraken_sim_latency(int ms) {
    volatile unsigned long i = 0;
static uint32_t prng(uint32_t *s) {
  *s = *s * 1664525u + 1013904223u;
  return *s;
}

    for (; i < (unsigned long)ms * 10000UL; i++);
}
#include <stdint.h>

void paper_kraken_synth_orderbook(uint64_t *bids, uint64_t *asks, size_t n) {
    for (size_t i = 0; i < n; i++) {
        bids[i] = 100000 + (i * 10);
        asks[i] = 100010 + (i * 10);
    }
}
