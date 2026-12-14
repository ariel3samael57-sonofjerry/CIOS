#include <stdint.h>

double cios_chaikin_mf(const double *high, const double *low,
                       const double *close, const double *vol,
                       size_t n, size_t len) {
    if (n == 0 || len < n) return 0.0;
    double num = 0.0, den = 0.0;
    for (size_t i = len - n; i < len; ++i) {
        double mfm = ((close[i] - low[i]) - (high[i] - close[i]))
                     / (high[i] - low[i]);
        num += mfm * vol[i];
        den += vol[i];
    }
    return den > 0.0 ? num / den : 0.0;
}
