#include "indicators.h"

double chaikin_money_flow(const double *high, const double *low,
                          const double *close, const double *volume,
                          int period, int idx) {
    if (idx < period - 1) return 0.0;
    double sum_mfv = 0.0, sum_vol = 0.0;
    for (int i = idx - period + 1; i <= idx; i++) {
        double mfm = ((close[i] - low[i]) - (high[i] - close[i])) /
                     (high[i] - low[i] + 1e-9);
        double mfv = mfm * volume[i];
        sum_mfv += mfv;
        sum_vol += volume[i];
    }
    return sum_vol > 0.0 ? sum_mfv / sum_vol : 0.0;
}
#include "indicators.h"

double cmf(const double *high, const double *low, const double *close,
           const double *vol, int n, int i) {
    double sum_mfv = 0.0, sum_vol = 0.0;
    for (int j = i - n + 1; j <= i; j++) {
        double mfm = ((close[j] - low[j]) - (high[j] - close[j])) / (high[j] - low[j]);
        double mfv = mfm * vol[j];
        sum_mfv += mfv; sum_vol += vol[j];
    }
    return sum_vol > 0.0 ? sum_mfv / sum_vol : 0.0;
}
