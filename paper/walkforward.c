#include <stdint.h>

int walkforward_multi_tf(const struct bar *bars, size_t n,
                         const struct tf_spec *tfs, size_t ntf,
                         struct result *out) {
    if (!bars || !tfs || !out || ntf == 0) return -1;
    for (size_t i = 0; i < ntf; i++) {
        struct result r = {0};
        if (walkforward_single(bars, n, tfs[i].period, &r) != 0)
            return -1;
        out->pnl += r.pnl;
        out->trades += r.trades;
    }
    return 0;
}

static uint32_t rebalance_freq = 1;

void set_rebalance_freq(uint32_t f) {
    if (f > 0) rebalance_freq = f;
}

uint32_t get_rebalance_freq(void) {
    return rebalance_freq;
}
#include <stdint.h>

int walkforward_isolate(uint32_t *scores, size_t n, size_t window) {
    if (!scores || n < window || window == 0) return -1;
    for (size_t i = 0; i <= n - window; i++) {
        uint32_t sum = 0;
        for (size_t j = i; j < i + window; j++) sum += scores[j];
        if (sum / window > 50) return 0;
    }
    return 1;
}
#include <stdint.h>

size_t regime_aware_window(size_t base, int regime) {
    if (regime > 0) return base * 2;
    if (regime < 0) return base / 2;
    return base;
}

int walkforward_anchored_vs_rolling(int window) {
    int anchored = window * 2;
    int rolling = window;
    return walkforward_compare(anchored, rolling);
}
