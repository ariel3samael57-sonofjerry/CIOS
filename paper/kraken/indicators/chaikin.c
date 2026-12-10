#include "chaikin.h"

double cmf(const double *high, const double *low, const double *close,
           const double *vol, int n, int len) {
    if (len < n) return 0.0;
    double sum_mfv = 0.0, sum_vol = 0.0;
    for (int i = len - n; i < len; i++) {
        double denom = high[i] - low[i];
        double mfm = denom ? ((close[i] - low[i]) - (high[i] - close[i])) / denom : 0.0;
        double mfv = mfm * vol[i];
        sum_mfv += mfv;
        sum_vol += vol[i];
    }
    return sum_vol ? sum_mfv / sum_vol : 0.0;
}
