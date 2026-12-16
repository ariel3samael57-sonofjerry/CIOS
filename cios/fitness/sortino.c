#include <math.h>

double cios_sortino(const double *r, int n, double rf) {
    if (n <= 0) return 0.0;
    double sum = 0.0;
    for (int i = 0; i < n; i++) sum += r[i];
    double mean = sum / n;
    double ds = 0.0;
    for (int i = 0; i < n; i++) {
        if (r[i] < rf) {
            double d = r[i] - rf;
            ds += d * d;
        }
    }
    double dstd = sqrt(ds / n);
    if (dstd == 0.0) return 0.0;
    return (mean - rf) / dstd;
}
