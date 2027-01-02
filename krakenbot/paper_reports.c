#include <math.h>
double realized_skewness(const double *rets, int n) {
    if (n < 3) return 0.0;
    double m = 0.0, m3 = 0.0, s = 0.0;
    for (int i = 0; i < n; i++) m += rets[i];
    m /= n;
    for (int i = 0; i < n; i++) { double d = rets[i] - m; s += d*d; m3 += d*d*d; }
    s = sqrt(s / n);
    return (s > 0.0) ? (m3 / n) / (s*s*s) : 0.0;
}
