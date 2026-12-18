/* MACD Histogram Filter
 * Returns 1 if the latest MACD histogram value is positive,
 * otherwise returns 0.
 * Relies on the existing EMA implementation in the indicator library.
 */

#include "indicator.h"

int macd_histogram_filter(const double *prices, size_t len,
                          int fast_period, int slow_period, int signal_period)
{
    if (len == 0 || fast_period <= 0 || slow_period <= 0 || signal_period <= 0)
        return 0;

    /* Ensure we have enough data for the slow EMA */
    if (len < (size_t)slow_period)
        return 0;

    double ema_fast[256];
    double ema_slow[256];
    double macd[256];
    double signal_line[256];

    /* Simple guard against overly large inputs for freestanding env */
    if (len > 256)
        len = 256;

    ema(prices, len, fast_period, ema_fast);
    ema(prices, len, slow_period, ema_slow);

    for (size_t i = 0; i < len; ++i)
        macd[i] = ema_fast[i] - ema_slow[i];

    ema(macd, len, signal_period, signal_line);

    double hist = macd[len - 1] - signal_line[len - 1];
    return hist > 0.0 ? 1 : 0;
}
