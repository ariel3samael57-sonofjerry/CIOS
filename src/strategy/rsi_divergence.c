#include <stdbool.h>

/* paper-only RSI divergence for backtests; no mainnet, no keys */
bool rsi_divergence_detector(const double *prices, const double *rsi,
                             int len, int lookback) {
    if (len < lookback + 2) return false;
    int i = len - 1;
    bool price_lower_high = prices[i] < prices[i - lookback] &&
                            prices[i - 1] > prices[i - lookback - 1];
    bool rsi_higher_high = rsi[i] > rsi[i - lookback] &&
                           rsi[i - 1] < rsi[i - lookback - 1];
    return price_lower_high && rsi_higher_high;
}
#include "indicators.h"

int rsi_divergence_filter(struct candle *c, int len) {
    double rsi = rsi_calc(c, len);
    if (rsi < 30 || rsi > 70) return 1;
    return 0;
}

void candidate_strategy_gen(struct strat *s) {
    if (rsi_divergence_filter(s->candles, 14)) s->valid = 0;
}
