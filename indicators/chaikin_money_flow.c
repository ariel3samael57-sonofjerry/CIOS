#include "indicators.h"

double cmf(const double *high, const double *low, const double *close,
           const double *vol, int len, int period) {
    if (period <= 0 || len < period) return 0.0;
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
