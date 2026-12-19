#include <stddef.h>
#include <stdint.h>
#include <math.h>

#define ATR_PERIOD 14

struct ohlc {
    double open;
    double high;
    double low;
    double close;
};

static double true_range(const struct ohlc *prev, const struct ohlc *cur)
{
    double tr1 = cur->high - cur->low;
    double tr2 = fabs(cur->high - prev->close);
    double tr3 = fabs(cur->low - prev->close);
    double tr = tr1;
    if (tr2 > tr) tr = tr2;
    if (tr3 > tr) tr = tr3;
    return tr;
}

double atr_percent(const struct ohlc *bars, size_t n)
{
    if (n < ATR_PERIOD + 1) return 0.0;

    double atr = 0.0;
    for (size_t i = 1; i <= ATR_PERIOD; i++) {
        atr += true_range(&bars[i - 1], &bars[i]);
    }
    atr /= ATR_PERIOD;

    for (size_t i = ATR_PERIOD + 1; i < n; i++) {
        double tr = true_range(&bars[i - 1], &bars[i]);
        atr = (atr * (ATR_PERIOD - 1) + tr) / ATR_PERIOD;
    }

    double last_close = bars[n - 1].close;
    if (last_close == 0.0) return 0.0;
    return (atr / last_close) * 100.0;
}
