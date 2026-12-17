#include <stddef.h>

double cios_sortino_downside(const double *r, size_t n, double rf) {
    double sum = 0.0, sumsq = 0.0;
    size_t d = 0;
    for (size_t i = 0; i < n; i++) {
        double dev = r[i] - rf;
        if (dev < 0.0) {
            sumsq += dev * dev;
            d++;
        }
    }
    return d ? (sumsq / d) : 0.0;
}
