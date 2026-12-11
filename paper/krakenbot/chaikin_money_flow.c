#include <stdint.h>

double cmf(double *high, double *low, double *close, double *vol, int n) {
    double mfv_sum = 0.0, v_sum = 0.0;
    for (int i = 0; i < n; i++) {
        double mfm = ((close[i] - low[i]) - (high[i] - close[i])) / (high[i] - low[i] + 1e-9);
        double mfv = mfm * vol[i];
        mfv_sum += mfv;
        v_sum += vol[i];
    }
    return v_sum > 0.0 ? mfv_sum / v_sum : 0.0;
}
