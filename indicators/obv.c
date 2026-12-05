#include <stdint.h>

typedef struct {
    double value;
} ObvState;

void obv_init(ObvState *s) {
    s->value = 0.0;
}

double obv_update(ObvState *s, double prev_close, double close, double volume) {
    if (close > prev_close) {
        s->value += volume;
    } else if (close < prev_close) {
        s->value -= volume;
    }
    return s->value;
}

/*
 * On-Balance Volume (OBV)
 * Paper-only indicator for krakenbot fitness functions.
 * No mainnet, no real wallets, no secrets.
 *
 * Usage:
 *   ObvState s;
 *   obv_init(&s);
 *   double obv = obv_update(&s, prev_close, close, volume);
 */
