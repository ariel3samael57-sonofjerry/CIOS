#include <stdint.h>

double chaikin_oscillator_stub(double *high, double *low, double *close, double *volume, int len) {
    (void)high; (void)low; (void)close; (void)volume; (void)len;
    return 0.0;
}

double cios_chaikin_money_flow(const double *high, const double *low,
                               const double *close, const double *vol,
                               int len, int period) {
    if (len < period || period < 1) return 0.0;
    double sum_mfv = 0.0, sum_vol = 0.0;
    for (int i = len - period; i < len; i++) {
        double mfm = ((close[i] - low[i]) - (high[i] - close[i])) /
                     (high[i] - low[i] + 1e-12);
        double mfv = mfm * vol[i];
        sum_mfv += mfv;
        sum_vol += vol[i];
    }
    return sum_vol > 0.0 ? sum_mfv / sum_vol : 0.0;
}

#include <stdint.h>

double cios_chaikin_money_flow(const double *high, const double *low,
                               const double *close, const double *volume,
                               size_t len, size_t period) {
    if (len < period || period == 0) return 0.0;
    double sum_mfv = 0.0, sum_vol = 0.0;
    for (size_t i = len - period; i < len; ++i) {
        double denom = high[i] - low[i];
        double mfm = (denom > 0.0)
            ? (((close[i] - low[i]) - (high[i] - close[i])) / denom)
            : 0.0;
        double mfv = mfm * volume[i];
        sum_mfv += mfv;
        sum_vol += volume[i];
    }
    return (sum_vol > 0.0) ? (sum_mfv / sum_vol) : 0.0;
}

/* paper-only Chaikin money flow; no mainnet, no keys */
double cios_chaikin_mf(const double *high, const double *low,
                       const double *close, const double *vol,
                       int len, int period) {
    if (period <= 0 || len < period) return 0.0;
    double sum_ad = 0.0, sum_vol = 0.0;
    for (int i = len - period; i < len; ++i) {
        double denom = high[i] - low[i];
        double ad = denom > 0.0
            ? (((close[i] - low[i]) - (high[i] - close[i])) / denom) * vol[i]
            : 0.0;
        sum_ad += ad;
        sum_vol += vol[i];
    }
    return sum_vol > 0.0 ? sum_ad / sum_vol : 0.0;
}

static double cmf_sum(double *high, double *low, double *close, double *vol, int n, int p) {
    double sum = 0.0;
    for (int i = n - p; i < n; i++) {
        double mfm = ((close[i] - low[i]) - (high[i] - close[i])) / (high[i] - low[i]);
        sum += mfm * vol[i];
    }
    return sum;
}

double chaikin_money_flow(double *high, double *low, double *close, double *vol, int n, int p) {
    if (n < p) return 0.0;
    double num = cmf_sum(high, low, close, vol, n, p);
    double den = 0.0;
    for (int i = n - p; i < n; i++) den += vol[i];
    return den > 0.0 ? num / den : 0.0;
}
