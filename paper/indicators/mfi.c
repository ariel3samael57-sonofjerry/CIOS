#include <stddef.h>

static double tp(double h, double l, double c) { return (h + l + c) / 3.0; }

double mfi(const double *high, const double *low, const double *close,
           const double *vol, size_t len, int period) {
    if (!high || !low || !close || !vol || len < (size_t)period || period < 2)
        return 0.0;
    double pmf = 0.0, nmf = 0.0;
    double prev = tp(high[0], low[0], close[0]);
    for (size_t i = 1; i < len; ++i) {
        double curr = tp(high[i], low[i], close[i]);
        double mf = curr * vol[i];
        if (curr > prev) pmf += mf;
        else if (curr < prev) nmf += mf;
        prev = curr;
        if (i >= (size_t)period) {
            if (i > (size_t)period) {
                double old = tp(high[i-period], low[i-period], close[i-period]) *
                             vol[i-period];
                if (tp(high[i-period+1],low[i-period+1],close[i-period+1]) > tp(high[i-period],low[i-period],close[i-period]))
                    pmf -= old;
                else nmf -= old;
            }
        }
    }
    double mr = (nmf == 0.0) ? 100.0 : pmf / nmf;
    return 100.0 - (100.0 / (1.0 + mr));
}
