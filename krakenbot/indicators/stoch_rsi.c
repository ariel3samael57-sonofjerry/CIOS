#include <stddef.h>

static double minv(const double *p, size_t n) {
    double m = p[0]; for (size_t i=1;i<n;i++) if (p[i]<m) m=p[i]; return m;
}
static double maxv(const double *p, size_t n) {
    double m = p[0]; for (size_t i=1;i<n;i++) if (p[i]>m) m=p[i]; return m;
}

double stoch_rsi(const double *rsi, size_t len, size_t period) {
    if (len < period) return 0.0;
    const double *w = rsi + len - period;
    double mn = minv(w, period);
    double mx = maxv(w, period);
    if (mx == mn) return 0.0;
    return (w[period-1] - mn) / (mx - mn);
}
