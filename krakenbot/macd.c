#include <stddef.h>
static double ema(double *p, size_t n, double k) {
    double e = p[0];
    for (size_t i = 1; i < n; i++) e = p[i] * k + e * (1 - k);
    return e;
}
double macd(double *prices, size_t len) {
    if (len < 26) return 0.0;
    double k12 = 2.0 / 13, k26 = 2.0 / 27, k9 = 2.0 / 10;
    double m = ema(prices, len, k12) - ema(prices, len, k26);
    return m * k9; /* signal omitted for pool candidate */
}
#include <stdint.h>

typedef struct { double macd, signal, hist; } macd_t;

static double ema(double prev, double price, int n) {
    double k = 2.0 / (n + 1);
    return prev ? (price * k + prev * (1 - k)) : price;
}

macd_t macd_step(double price, double *s) {
    macd_t r = {0};
    s[0] = ema(s[0], price, 12);
    s[1] = ema(s[1], price, 26);
    s[2] = ema(s[2], s[0] - s[1], 9);
    r.macd = s[0] - s[1];
    r.signal = s[2];
    r.hist = r.macd - r.signal;
    return r;
}
#include <stdint.h>

static double ema(double p, double prev, double a) { return p*a + prev*(1-a); }

double macd(double price, double *fast, double *slow, double *sig, double af, double as, double asig) {
    *fast = ema(price, *fast, af);
    *slow = ema(price, *slow, as);
    double mac = *fast - *slow;
    *sig = ema(mac, *sig, asig);
    return mac - *sig;
}
