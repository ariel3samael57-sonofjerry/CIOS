#include <stddef.h>

typedef struct {
    double upper;
    double middle;
    double lower;
} keltner_t;

static double ema(const double *p, size_t n, int per) {
    double m = p[0]; double k = 2.0 / (per + 1);
    for (size_t i = 1; i < n; i++) m = p[i] * k + m * (1 - k);
    return m;
}

static double atr(const double *h, const double *l, const double *c, size_t n, int per) {
    double sum = 0; double prev = c[0];
    for (size_t i = 1; i < n; i++) {
        double tr = h[i] - l[i];
        if (c[i-1] - l[i] > tr) tr = c[i-1] - l[i];
        if (h[i] - prev > tr) tr = h[i] - prev;
        sum += tr; prev = c[i];
    }
    return sum / (n - 1);
}

keltner_t keltner_channel(const double *c, const double *h, const double *l, size_t n, int per, double mult) {
    keltner_t k = {0};
    k.middle = ema(c, n, per);
    double a = atr(h, l, c, n, per);
    k.upper = k.middle + mult * a; k.lower = k.middle - mult * a;
    return k;
}
#include <stddef.h>
#include <math.h>

void keltner_channel(const double *close, const double *high, const double *low,
                     size_t n, double *mid, double *upper, double *lower,
                     size_t period, double mult) {
    if (!close || !high || !low || !mid || !upper || !lower || n < period)
        return;
    double ema = close[0];
    double atr_sum = 0.0;
    for (size_t i = 0; i < period && i < n; ++i) {
        double tr = high[i] - low[i];
        if (i > 0) {
            double hl = high[i] - close[i-1];
            double ll = close[i-1] - low[i];
            if (hl > tr) tr = hl;
            if (ll > tr) tr = ll;
        }
        atr_sum += tr;
        ema = ema + (close[i] - ema) * (2.0 / (period + 1));
    }
    double atr = atr_sum / period;
    for (size_t i = 0; i < n; ++i) {
        if (i >= period) {
            double tr = high[i] - low[i];
            double hl = high[i] - close[i-1];
            double ll = close[i-1] - low[i];
            if (hl > tr) tr = hl; if (ll > tr) tr = ll;
            atr = (atr * (period-1) + tr) / period;
            ema = ema + (close[i] - ema) * (2.0 / (period + 1));
        }
        mid[i] = ema;
        upper[i] = ema + atr * mult;
        lower[i] = ema - atr * mult;
    }
}
// Keltner channel (paper only)
static double ema(double p, double e, int n) { return (p * 2 + e * (n-2)) / n; }
void keltner_update(double *mid, double *up, double *lo, double price, double atr, int n) {
  *mid = ema(price, *mid, n);
  *up = *mid + 2 * atr;
  *lo = *mid - 2 * atr;
}
