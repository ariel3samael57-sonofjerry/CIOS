/* Donchian Channel breakout indicator implementation.
 * Computes upper and lower bands over a rolling period and generates
 * breakout signals: 1 for bullish (close > upper), -1 for bearish
 * (close < lower), 0 otherwise.
 *
 * This file is freestanding C11, suitable for the CIOS kernel.
 */

#include <stddef.h>

/* Compute Donchian upper and lower bands.
 * high, low: input price arrays of length len.
 * period: look‑back window size (must be >=1).
 * upper, lower: output arrays of length len; values are 0 for indices
 * where the period is not yet satisfied.
 */
void donchian_compute(const double *high, const double *low,
                      size_t len, size_t period,
                      double *upper, double *lower)
{
    if (period == 0 || len == 0) {
        return;
    }
    for (size_t i = 0; i < len; ++i) {
        if (i + 1 < period) {
            upper[i] = 0.0;
            lower[i] = 0.0;
            continue;
        }
        double max_h = high[i - period + 1];
        double min_l = low[i - period + 1];
        for (size_t j = i - period + 2; j <= i; ++j) {
            if (high[j] > max_h) max_h = high[j];
            if (low[j] < min_l) min_l = low[j];
        }
        upper[i] = max_h;
        lower[i] = min_l;
    }
}

/* Generate Donchian breakout signals.
 * close: closing price array of length len.
 * upper, lower: pre‑computed band arrays (same length).
 * signal_out: output array of ints; each element set to 1, -1, or 0.
 */
void donchian_signal(const double *close,
                     const double *upper, const double *lower,
                     size_t len, int *signal_out)
{
    for (size_t i = 0; i < len; ++i) {
        if (upper[i] == 0.0 && lower[i] == 0.0) {
            signal_out[i] = 0;
            continue;
        }
        if (close[i] > upper[i]) {
            signal_out[i] = 1;
        } else if (close[i] < lower[i]) {
            signal_out[i] = -1;
        } else {
            signal_out[i] = 0;
        }
    }
}

/* Exported symbols for external linkage */
__attribute__((visibility("default"))) void donchian_compute(const double *, const double *, size_t, size_t, double *, double *);
__attribute__((visibility("default"))) void donchian_signal(const double *, const double *, const double *, size_t, int *);
