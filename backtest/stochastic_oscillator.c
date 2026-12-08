#include <stddef.h>
#include <stdint.h>

/* Compute Stochastic Oscillator (%K and %D) for a series of price data.
 * high, low, close: input arrays of length len.
 * period: look‑back window for %K (e.g., 14).
 * smooth: SMA window for %D (e.g., 3).
 * out_k, out_d: caller‑provided buffers of length len for results.
 * For indices where insufficient data exists, outputs are set to 0.0.
 */
void stochastic_oscillator(const double *high,
                           const double *low,
                           const double *close,
                           size_t len,
                           size_t period,
                           size_t smooth,
                           double *out_k,
                           double *out_d)
{
    size_t i, j;
    double min_low, max_high, range;

    /* Compute %K */
    for (i = 0; i < len; ++i) {
        if (i + 1 < period) {
            out_k[i] = 0.0;
            continue;
        }
        min_low = low[i];
        max_high = high[i];
        for (j = i + 1 - period; j <= i; ++j) {
            if (low[j] < min_low) min_low = low[j];
            if (high[j] > max_high) max_high = high[j];
        }
        range = max_high - min_low;
        out_k[i] = (range == 0.0) ? 0.0 : ((close[i] - min_low) / range) * 100.0;
    }

    /* Compute %D as SMA of %K */
    for (i = 0; i < len; ++i) {
        if (i + 1 < period + smooth - 1) {
            out_d[i] = 0.0;
            continue;
        }
        double sum = 0.0;
        for (j = i + 1 - smooth; j <= i; ++j) {
            sum += out_k[j];
        }
        out_d[i] = sum / (double)smooth;
    }
}

