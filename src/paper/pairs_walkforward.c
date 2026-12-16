#include <stdint.h>

/* paper-only walk-forward on pairs spreads; no mainnet, no keys */
int32_t walkforward_pairs_spread(const int32_t *prices_a, const int32_t *prices_b, uint32_t n, int32_t threshold) {
    if (!prices_a || !prices_b || n < 2) return 0;
    int32_t pos = 0;
    int32_t pnl = 0;
    for (uint32_t i = 1; i < n; ++i) {
        int32_t spread = prices_a[i] - prices_b[i];
        if (pos == 0 && spread > threshold) { pos = -1; }
        else if (pos == 0 && spread < -threshold) { pos = 1; }
        else if (pos == 1 && spread >= 0) { pnl += spread; pos = 0; }
        else if (pos == -1 && spread <= 0) { pnl -= spread; pos = 0; }
    }
    return pnl;
}
