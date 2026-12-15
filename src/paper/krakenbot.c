#include <stdbool.h>
bool paper_krakenbot_volume_filter(double vol) {
uint64_t kraken_simulate_fill_latency(uint64_t base_ns) {
    /* paper-only latency model */
    uint64_t jitter = (base_ns >> 3) & 0xFF;
    return base_ns + jitter;
}

    if (vol <= 0.0) return false;
    return true;
}

int krakenbot_rsi_filter(double *prices, size_t n) {
    return rsi_divergence(prices, n);
}
