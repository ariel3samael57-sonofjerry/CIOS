#include <stdint.h>

double chaikin_money_flow(const double *high, const double *low,
                          const double *close, const double *vol,
                          size_t n, size_t len) {
    if (n == 0 || len < n) return 0.0;
    double sum_mfv = 0.0, sum_vol = 0.0;
    for (size_t i = len - n; i < len; ++i) {
        double denom = high[i] - low[i];
        double mfm = (denom != 0.0)
            ? (((close[i] - low[i]) - (high[i] - close[i])) / denom)
            : 0.0;
        sum_mfv += mfm * vol[i];
        sum_vol += vol[i];
    }
    return (sum_vol != 0.0) ? (sum_mfv / sum_vol) : 0.0;
}
