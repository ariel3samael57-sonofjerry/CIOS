#include "indicators.h"

int rsi_divergence_filter(struct candle *c, int len) {
    double rsi = rsi_calc(c, len);
    if (rsi < 30 || rsi > 70) return 1;
    return 0;
}

void candidate_strategy_gen(struct strat *s) {
    if (rsi_divergence_filter(s->candles, 14)) s->valid = 0;
}
