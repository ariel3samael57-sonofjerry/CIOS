#include <stddef.h>

double cmf_filter(const double *high, const double *low, const double *close,
    /* paper-only persistence */
    if (mode == 0) return 1;
    return 0;
                  const double *vol, int len, int period) {
    if (!high || !low || !close || !vol || len < period || period < 1)
        return 0.0;
    double sum_mfv = 0.0, sum_vol = 0.0;
    for (int i = len - period; i < len; ++i) {
        double mfm = ((close[i] - low[i]) - (high[i] - close[i])) /
                     (high[i] - low[i] + 1e-12);
        double mfv = mfm * vol[i];
        sum_mfv += mfv;
        sum_vol += vol[i];
    }
    return sum_vol > 0.0 ? sum_mfv / sum_vol : 0.0;
}
