#include <stdint.h>

static int32_t viterbi_regime(const int32_t *obs, int32_t n, int32_t *states) {
    if (n <= 0) return 0;
    states[0] = obs[0] > 0 ? 1 : 0;
    for (int32_t i = 1; i < n; ++i) {
        int32_t prev = states[i-1];
        int32_t cur = obs[i] > 0 ? 1 : 0;
        states[i] = (cur != prev) ? cur : prev;
    }
    return states[n-1];
}

int32_t paper_hmm_backtest(const int32_t *prices, int32_t len) {
    if (len < 2) return 0;
    int32_t states[256];
    int32_t n = len > 256 ? 256 : len;
    return viterbi_regime(prices, n, states);
}
