#include <stdint.h>

static double session_volatility_filter(const double *prices, size_t n, double thresh) {
    if (n < 2) return 0.0;
    double sum = 0.0, sq = 0.0;
    for (size_t i = 0; i < n; i++) {
        sum += prices[i];
        sq += prices[i] * prices[i];
    }
    double mean = sum / n;
    double var = (sq / n) - (mean * mean);
    return (var > thresh) ? 0.0 : 1.0;
}
#include <stdint.h>

static double ema(double* p, int n, int len) {
    double k = 2.0 / (n + 1), e = p[0];
    for (int i = 1; i < len; i++) e = p[i] * k + e * (1 - k);
    return e;
}

double macd(double* closes, int len) {
    if (len < 26) return 0.0;
    return ema(closes, 12, len) - ema(closes, 26, len);
}
static double ema(double price, double prev, double alpha) {
    return alpha * price + (1.0 - alpha) * prev;
}

double mtf_ema_filter(double p1, double p5, double p15,
                      double *e1, double *e5, double *e15) {
    *e1 = ema(p1, *e1, 0.1);
    *e5 = ema(p5, *e5, 0.05);
    *e15 = ema(p15, *e15, 0.02);
    return (*e1 > *e5 && *e5 > *e15) ? 1.0 : 0.0;
}
