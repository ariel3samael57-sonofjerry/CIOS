#include <stdint.h>
#include <stddef.h>

typedef struct {
    double open;
    double high;
    double low;
    double close;
    uint64_t volume;
} ohlcv_t;

typedef struct {
    double alpha;
    double beta;
    double r_squared;
} linreg_t;

static linreg_t linreg(const double *y, size_t n) {
    double sx = 0.0, sy = 0.0, sxx = 0.0, sxy = 0.0;
    for (size_t i = 0; i < n; ++i) {
        double x = (double)i;
        sx += x;
        sy += y[i];
        sxx += x * x;
        sxy += x * y[i];
    }
    double denom = (double)n * sxx - sx * sx;
    linreg_t r = {0.0, 0.0, 0.0};
    if (denom != 0.0) {
        r.beta = ((double)n * sxy - sx * sy) / denom;
        r.alpha = (sy - r.beta * sx) / (double)n;
        double syy = 0.0;
        for (size_t i = 0; i < n; ++i) syy += y[i] * y[i];
        double ss_tot = syy - sy * sy / (double)n;
        double ss_res = 0.0;
        for (size_t i = 0; i < n; ++i) {
            double pred = r.alpha + r.beta * (double)i;
            ss_res += (y[i] - pred) * (y[i] - pred);
        }
        if (ss_tot > 0.0) r.r_squared = 1.0 - ss_res / ss_tot;
    }
    return r;
}

int walkforward_btc_mr_2026q2(const ohlcv_t *data, size_t n, double *out_scores) {
    if (!data || n < 2 || !out_scores) return -1;
    double closes[256];
    size_t len = n < 256 ? n : 256;
    for (size_t i = 0; i < len; ++i) closes[i] = data[i].close;
    linreg_t lr = linreg(closes, len);
    out_scores[0] = lr.r_squared;
    return 0;
}
