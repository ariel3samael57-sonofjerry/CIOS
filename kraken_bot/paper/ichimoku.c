#include <stdint.h>

typedef struct {
    double tenkan;
    double kijun;
    double senkou_a;
    double senkou_b;
    double chikou;
} Ichimoku;

static double highest(const double *h, size_t n) {
    double m = h[0];
    for (size_t i = 1; i < n; ++i) if (h[i] > m) m = h[i];
    return m;
}

static double lowest(const double *l, size_t n) {
    double m = l[0];
    for (size_t i = 1; i < n; ++i) if (l[i] < m) m = l[i];
    return m;
}

Ichimoku ichimoku_calc(const double *high, const double *low, const double *close, size_t n) {
    Ichimoku r = {0};
    if (n < 52) return r;

    r.tenkan = (highest(high + n - 9, 9) + lowest(low + n - 9, 9)) / 2.0;
    r.kijun = (highest(high + n - 26, 26) + lowest(low + n - 26, 26)) / 2.0;
    r.senkou_a = (r.tenkan + r.kijun) / 2.0;
    r.senkou_b = (highest(high + n - 52, 52) + lowest(low + n - 52, 52)) / 2.0;
    r.chikou = close[n - 1];

    return r;
}

int ichimoku_bullish(const Ichimoku *i, double price) {
    if (!i) return 0;
    double cloud_top = i->senkou_a > i->senkou_b ? i->senkou_a : i->senkou_b;
    double cloud_bot = i->senkou_a < i->senkou_b ? i->senkou_a : i->senkou_b;
    return price > cloud_top && i->tenkan > i->kijun;
}
