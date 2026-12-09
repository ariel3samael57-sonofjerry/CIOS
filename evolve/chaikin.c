#include <stdint.h>

double cmf(const double *high, const double *low, const double *close,
           const double *vol, int n, int period) {
    double sum_mfv = 0.0, sum_vol = 0.0;
    for (int i = n - period; i < n; i++) {
        double mfm = ((close[i] - low[i]) - (high[i] - close[i])) /
                     (high[i] - low[i]);
        double mfv = mfm * vol[i];
        sum_mfv += mfv;
        sum_vol += vol[i];
    }
    return sum_vol > 0.0 ? sum_mfv / sum_vol : 0.0;
}
