#include <stdint.h>

static double cmf(const double *high, const double *low, const double *close, const double *vol, int n) {
    double sum_mf = 0.0, sum_vol = 0.0;
    for (int i = 0; i < n; i++) {
        double mf = ((close[i] - low[i]) - (high[i] - close[i])) / (high[i] - low[i] + 1e-9) * vol[i];
        sum_mf += mf; sum_vol += vol[i];
    }
    return sum_vol > 0.0 ? sum_mf / sum_vol : 0.0;
}
