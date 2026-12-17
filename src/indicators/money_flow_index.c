#include <stddef.h>

double money_flow_index(const double *high, const double *low, const double *close,
                        const double *volume, size_t len, int period) {
    if (len < (size_t)period + 1) return 0.0;
    double pmf = 0.0, nmf = 0.0;
    for (size_t i = 1; i < len; ++i) {
        double tp = (high[i] + low[i] + close[i]) / 3.0;
        double prev_tp = (high[i-1] + low[i-1] + close[i-1]) / 3.0;
        double mf = tp * volume[i];
        if (tp > prev_tp) pmf += mf;
        else if (tp < prev_tp) nmf += mf;
    }
    double mfr = (nmf == 0.0) ? 100.0 : pmf / nmf;
    return 100.0 - (100.0 / (1.0 + mfr));
}
