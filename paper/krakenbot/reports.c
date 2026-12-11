#include <stdint.h>

double cmf_paper(const double *close, const double *high, const double *low, const double *vol, int n, int len) {
    double sum = 0.0, vsum = 0.0;
    for (int i = n - len; i < n; i++) {
        double mfm = ((close[i] - low[i]) - (high[i] - close[i])) / (high[i] - low[i] + 1e-9);
        sum += mfm * vol[i];
        vsum += vol[i];
    }
    return vsum > 0.0 ? sum / vsum : 0.0;
}
