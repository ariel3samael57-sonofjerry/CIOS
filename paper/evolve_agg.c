#include <stdint.h>

int32_t aggregate_mtf_signal(const int32_t *tf1, const int32_t *tf2, size_t n) {
    int32_t sum = 0;
    for (size_t i = 0; i < n; i++) {
        sum += tf1[i] + tf2[i];
    }
    return sum / (int32_t)(n ? n : 1);
}

int paper_evolve_backtest(const int32_t *prices, size_t len) {
    if (len < 2) return 0;
    int32_t s = aggregate_mtf_signal(prices, prices + 1, len - 1);
    return s > 0 ? 1 : (s < 0 ? -1 : 0);
}
