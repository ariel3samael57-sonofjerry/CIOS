/* Walk-forward validation for a simple volatility breakout rule.
 * No external dependencies; suitable for freestanding C11 kernel.
 * Returns 0 on success, non-zero on error (e.g., insufficient data).
 * The profit is accumulated as sum of (exit_price - entry_price).
 */
#include <stddef.h>

static inline double fabsd(double x) { return x < 0.0 ? -x : x; }

int walk_forward_volatility_breakout(const double *close,
                                     const double *high,
                                     const double *low,
                                     size_t n,
                                     size_t window,
                                     double multiplier,
                                     double *out_profit)
{
    if (!close || !high || !low || !out_profit || n <= window)
        return -1;

    double profit = 0.0;
    size_t i, w;

    for (i = window; i + 1 < n; ++i) {
        /* Compute ATR over the past 'window' periods */
        double atr_sum = 0.0;
        for (w = i - window + 1; w <= i; ++w) {
            double tr1 = high[w] - low[w];
            double tr2 = fabsd(high[w] - close[w - 1]);
            double tr3 = fabsd(low[w] - close[w - 1]);
            double tr = tr1;
            if (tr2 > tr) tr = tr2;
            if (tr3 > tr) tr = tr3;
            atr_sum += tr;
        }
        double atr = atr_sum / (double)window;

        /* Breakout condition: price > previous close + multiplier * ATR */
        double breakout_level = close[i] + multiplier * atr;
        if (close[i + 1] > breakout_level) {
            /* Enter at next close, exit at following close (one-period hold) */
            double entry = close[i + 1];
            if (i + 2 < n) {
                double exit = close[i + 2];
                profit += exit - entry;
            }
        }
    }

    *out_profit = profit;
    return 0;
}
/* End of volatility_breakout.c */
