#include "atr_stop.h"

static double true_range(double high, double low, double prev_close) {
    double tr1 = high - low;
    double tr2 = high - prev_close;
    if (tr2 < 0.0) tr2 = -tr2;
    double tr3 = low - prev_close;
    if (tr3 < 0.0) tr3 = -tr3;
    double max = tr1;
    if (tr2 > max) max = tr2;
    if (tr3 > max) max = tr3;
    return max;
}

double atr_compute(const double *high, const double *low, const double *close,
                   unsigned int len, unsigned int period) {
    if (!high || !low || !close || len == 0 || period == 0 || period > len) {
        return 0.0;
    }
    double sum = 0.0;
    unsigned int i;
    for (i = 1; i < period; ++i) {
        sum += true_range(high[i], low[i], close[i - 1]);
    }
    double atr = sum / (double)period;
    for (i = period; i < len; ++i) {
        double tr = true_range(high[i], low[i], close[i - 1]);
        atr = ((atr * (period - 1)) + tr) / (double)period;
    }
    return atr;
}

double atr_trailing_stop(double price, double prev_stop, double atr,
                         double multiplier, int is_long) {
    if (atr <= 0.0 || multiplier <= 0.0) {
        return prev_stop;
    }
    double stop = is_long ? price - multiplier * atr
                          : price + multiplier * atr;
    if (prev_stop == 0.0) {
        return stop;
    }
    if (is_long) {
        return (stop > prev_stop) ? stop : prev_stop;
    } else {
        return (stop < prev_stop) ? stop : prev_stop;
    }
}
