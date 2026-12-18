#include <stddef.h>

int64_t obv_update(int64_t close, int64_t volume, int64_t prev_obv, int64_t prev_close) {
    if (close > prev_close) return prev_obv + volume;
    if (close < prev_close) return prev_obv - volume;
    return prev_obv;
}

int obv_divergence(int64_t price_delta, int64_t obv_delta) {
    if (price_delta > 0 && obv_delta < 0) return 1;
    if (price_delta < 0 && obv_delta > 0) return -1;
    return 0;
}

double obv(const double *close, const double *volume, size_t len) {
    if (len == 0) return 0.0;
    double res = 0.0;
    for (size_t i = 1; i < len; ++i) {
        if (close[i] > close[i-1]) res += volume[i];
        else if (close[i] < close[i-1]) res -= volume[i];
    }
    return res;
}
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
