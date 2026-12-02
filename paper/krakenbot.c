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
