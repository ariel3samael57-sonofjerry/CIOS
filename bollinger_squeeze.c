/* bollinger_squeeze.c
 * Simple backtest harness for detecting a breakout after a Bollinger
 * squeeze. No external dependencies beyond the C standard library.
 * The core function returns 1 when a breakout is detected, 0 otherwise.
 */

#include <stddef.h>
#include <math.h>

/* Compute mean of an array segment */
static double mean(const double *data, size_t start, size_t count)
{
    double sum = 0.0;
    for (size_t i = 0; i < count; ++i) {
        sum += data[start + i];
    }
    return sum / (double)count;
}

/* Compute standard deviation of an array segment */
static double stddev(const double *data, size_t start, size_t count, double avg)
{
    double var = 0.0;
    for (size_t i = 0; i < count; ++i) {
        double diff = data[start + i] - avg;
        var += diff * diff;
    }
    return sqrt(var / (double)count);
}

/* Detect breakout after a Bollinger squeeze.
 * prices   : array of price data (e.g., closing prices)
 * len      : number of elements in prices
 * period   : look‑back window for Bollinger calculation (typical 20)
 * squeeze_factor : multiplier of the moving average that defines a squeeze.
 *                  Smaller values mean tighter squeezes.
 * Returns 1 if a breakout is detected, 0 otherwise.
 */
int bollinger_squeeze_breakout(const double *prices, size_t len,
                               size_t period, double squeeze_factor)
{
    if (len < period * 2 || period == 0) {
        return 0;
    }

    int in_squeeze = 0;
    for (size_t i = period; i < len; ++i) {
        double avg = mean(prices, i - period, period);
        double sd  = stddev(prices, i - period, period, avg);
        double band_width = 4.0 * sd;               /* upper - lower */
        double squeeze_thresh = squeeze_factor * avg;/* absolute width */

        if (!in_squeeze) {
            if (band_width < squeeze_thresh) {
                in_squeeze = 1;                     /* entered squeeze */
            }
        } else {
            /* Look for breakout: price moves outside the bands */
            double upper = avg + 2.0 * sd;
            double lower = avg - 2.0 * sd;
            double price = prices[i];
            if (price > upper || price < lower) {
                return 1;                           /* breakout found */
            }
            /* If squeeze ends without breakout, reset */
            if (band_width >= squeeze_thresh) {
                in_squeeze = 0;
            }
        }
    }
    return 0;
}

#ifdef TEST_BOLLINGER_SQUEEZE
#include <stdio.h>
int main(void)
{
    /* Simple synthetic series: flat, squeeze, then breakout up */
    double data[] = {
        100,100,100,100,100,100,100,100,100,100,
        100,100,100,100,100,100,100,100,100,100, /* period */
        100,100,100,100,100,100,100,100,100,100, /* tight squeeze */
        105,106,108,110,112
    };
    size_t len = sizeof(data)/sizeof(data[0]);
    int res = bollinger_squeeze_breakout(data, len, 20, 0.02);
    printf("Breakout detected: %s\\n", res ? "YES" : "NO");
    return 0;
}
#endif
```
