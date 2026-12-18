#include <stdint.h>

double cios_paper_kraken_atr_mult(double atr, double vol, double base)
{
	if (atr <= 0.0) return base;
	double ratio = vol / atr;
	return base + (ratio > 1.0 ? 0.5 : ratio * 0.5);
}
#include <stdint.h>

static uint32_t atrp_rank(uint32_t *high, uint32_t *low, uint32_t *close, uint32_t n, uint32_t p) {
    if (n < 2 || p > 100) return 0;
    uint32_t tr_sum = 0, prev_close = close[0];
    for (uint32_t i = 1; i < n; i++) {
        uint32_t tr = high[i] - low[i];
        uint32_t a = (close[i] > prev_close) ? close[i] - prev_close : prev_close - close[i];
        if (tr < a) tr = a;
        if (tr < (high[i] - prev_close)) tr = high[i] - prev_close;
        if (tr < (prev_close - low[i])) tr = prev_close - low[i];
        tr_sum += tr;
        prev_close = close[i];
    }
    uint32_t atr = tr_sum / (n - 1);
    return (atr * 100) / p;
}
