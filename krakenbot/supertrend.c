#include "supertrend.h"

static double atr(const double *high, const double *low, const double *close, int n, int period) {
    double sum = 0.0;
    for (int i = n - period + 1; i <= n; i++) {
        double tr = high[i] - low[i];
        if (i > 0) {
            double hl = high[i] - close[i-1];
            double ll = close[i-1] - low[i];
            if (hl > tr) tr = hl;
            if (ll > tr) tr = ll;
        }
        sum += tr;
    }
    return sum / period;
}

double supertrend(const double *high, const double *low, const double *close, int n, double mult, int period) {
    if (n < period) return 0.0;
    double a = atr(high, low, close, n, period);
    double basic = ((high[n] + low[n]) / 2.0) + (mult * a);
    static double prev = 0.0;
    double st = (close[n-1] > prev) ? basic : ((high[n] + low[n]) / 2.0) - (mult * a);
    prev = st;
    return st;
}
