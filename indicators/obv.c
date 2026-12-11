double cios_obv(double close, double prev_close, double vol, double prev) {
	if (close > prev_close) return prev + vol;
	if (close < prev_close) return prev - vol;
	return prev;
}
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

/* ensure single definition */
long compute_obv(long close, long prev_close, long vol, long prev_obv) {
    return obv(close, prev_close, vol, prev_obv);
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
