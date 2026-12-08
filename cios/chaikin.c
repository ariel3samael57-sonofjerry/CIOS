#include <stddef.h>

static double cmf_sum(const double *h, const double *l, const double *c, const double *v, int p, int i) {
    double num = 0.0, den = 0.0, vol = 0.0;
    for (int k = i - p + 1; k <= i; ++k) {
        double mfm = ((c[k] - l[k]) - (h[k] - c[k])) / (h[k] - l[k]);
        num += mfm * v[k];
        vol += v[k];
    }
    return vol > 0.0 ? num / vol : 0.0;
}

double cios_chaikin_mf(const double *high, const double *low, const double *close, const double *vol, int len, int period) {
    if (len < period || period < 1) return 0.0;
    return cmf_sum(high, low, close, vol, period, len - 1);
}
