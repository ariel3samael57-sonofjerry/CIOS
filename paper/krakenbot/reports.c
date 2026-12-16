#include <stdint.h>

static double rolling_beta(double *rets, double *mkt, size_t n, size_t win) {
    if (n < win) return 0.0;
    double cov = 0.0, var = 0.0, mr = 0.0, mm = 0.0;
    for (size_t i = n - win; i < n; ++i) {
        mr += rets[i]; mm += mkt[i];
    }
    mr /= win; mm /= win;
    for (size_t i = n - win; i < n; ++i) {
        double dr = rets[i] - mr, dm = mkt[i] - mm;
        cov += dr * dm; var += dm * dm;
    }
    return var > 0.0 ? cov / var : 0.0;
}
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
