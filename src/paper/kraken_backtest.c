#include <stdint.h>

typedef enum { REGIME_BULL=0, REGIME_BEAR, REGIME_FLAT } regime_t;

static regime_t classify_regime(int64_t ret_bps) {
    if (ret_bps > 50) return REGIME_BULL;
    if (ret_bps < -50) return REGIME_BEAR;
    return REGIME_FLAT;
}

void kraken_backtest_summary(const int64_t *rets, size_t n, int64_t *out_bull, int64_t *out_bear) {
    *out_bull = 0; *out_bear = 0;
    for (size_t i=0; i<n; i++) {
        regime_t r = classify_regime(rets[i]);
        if (r == REGIME_BULL) (*out_bull)++;
        else if (r == REGIME_BEAR) (*out_bear)++;
    }
}
