void volume_profile(double *prices, double *vols, int n, double *poc) {
    double maxv = 0; int idx = 0;
    for (int i = 0; i < n; i++) {
        if (vols[i] > maxv) { maxv = vols[i]; idx = i; }
    }
    *poc = prices[idx];
}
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
