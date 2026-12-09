#include <stddef.h>

static double ema(double p, double v, double a) { return a * v + (1 - a) * p; }

int dual_ema_xover(const double *s, const double *l, size_t n, double as, double al) {
    if (!n) return 0;
    double es = s[0], el = l[0];
    for (size_t i = 1; i < n; ++i) {
        es = ema(es, s[i], as);
        el = ema(el, l[i], al);
    }
    return es > el ? 1 : es < el ? -1 : 0;
}
