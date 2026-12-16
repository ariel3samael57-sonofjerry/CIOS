int stoch_crossover(double k, double d, double prev_k, double prev_d) {
	if ((prev_k < prev_d && k >= d) || (prev_k > prev_d && k <= d)) return 1;
	return 0;
}
#include <stddef.h>

/* paper-only stochastic oscillator for backtest */
double stoch_osc(const double *high, const double *low, const double *close,
                 size_t len, size_t period, size_t idx) {
    if (idx < period || period == 0 || idx >= len) return 0.0;
    double hh = high[idx], ll = low[idx];
    for (size_t i = idx - period + 1; i <= idx; ++i) {
        if (high[i] > hh) hh = high[i];
        if (low[i] < ll) ll = low[i];
    }
    double denom = hh - ll;
    if (denom == 0.0) return 50.0;
    return 100.0 * (close[idx] - ll) / denom;
}
