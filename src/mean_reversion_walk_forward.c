#include <stddef.h>

/* Walk-forward validation for a simple mean-reversion strategy.
 *   prices : array of price data (chronological order)
 *   len    : number of price points
 *   window : look-back window for moving average (must be >0 and <len)
 *   threshold : deviation from the average that triggers a trade
 *
 * Returns the cumulative profit (positive = gain, negative = loss).
 * No dynamic allocation or libc calls are used – suitable for a freestanding
 * environment.
 */
double walk_forward_mean_reversion(const double *prices, size_t len,
                                   size_t window, double threshold)
{
    if (prices == NULL || len == 0 || window == 0 || window >= len) {
        return 0.0;
    }

    double profit = 0.0;
    size_t i, j;

    for (i = window; i + 1 < len; ++i) {
        double sum = 0.0;
        for (j = i - window; j < i; ++j) {
            sum += prices[j];
        }
        double avg = sum / (double)window;

        double position = 0.0; /* +1 = long, -1 = short, 0 = flat */
        if (prices[i] < avg - threshold) {
            position = 1.0;
        } else if (prices[i] > avg + threshold) {
            position = -1.0;
        }

        profit += position * (prices[i + 1] - prices[i]);
    }

    return profit;
}

/* Simple signal function for unit-testing: returns 1.0 for long,
 * -1.0 for short, 0.0 for no position based on the same logic. */
double mean_reversion_signal(const double *prices, size_t len,
                             size_t window, double threshold, size_t idx)
{
    if (prices == NULL || len == 0 || window == 0 || idx < window || idx >= len) {
        return 0.0;
    }

    double sum = 0.0;
    size_t j;
    for (j = idx - window; j < idx; ++j) {
        sum += prices[j];
    }
    double avg = sum / (double)window;

    if (prices[idx] < avg - threshold) {
        return 1.0;
    } else if (prices[idx] > avg + threshold) {
        return -1.0;
    }
    return 0.0;
}
