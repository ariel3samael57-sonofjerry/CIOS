#include <stddef.h>

typedef struct {
    double slope;
    double intercept;
    double upper;
    double lower;
} linreg_channel_t;

static double mean(const double *x, size_t n) {
    double s = 0.0;
    for (size_t i = 0; i < n; i++) s += x[i];
    return s / n;
}

linreg_channel_t linreg_channel(const double *prices, size_t n, double dev) {
    linreg_channel_t ch = {0};
    if (n < 2) return ch;
    double sx = 0, sy = 0, sxx = 0, sxy = 0;
    for (size_t i = 0; i < n; i++) {
        double x = (double)i;
        sx += x; sy += prices[i]; sxx += x*x; sxy += x*prices[i];
    }
    double d = n*sxx - sx*sx;
    ch.slope = (n*sxy - sx*sy) / d;
    ch.intercept = (sy - ch.slope * sx) / n;
    double std = 0.0;
    for (size_t i = 0; i < n; i++) {
        double y = ch.slope*(double)i + ch.intercept;
        double e = prices[i] - y; std += e*e;
    }
    std = dev * __builtin_sqrt(std / n);
    ch.upper = ch.slope*(double)(n-1) + ch.intercept + std;
    ch.lower = ch.slope*(double)(n-1) + ch.intercept - std;
    return ch;
}
