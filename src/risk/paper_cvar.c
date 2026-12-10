#include <stddef.h>
double cvar_paper(double *r, size_t n, double a) {
    if (!r || !n || a <= 0.0 || a >= 1.0) return 0.0;
    size_t k = (size_t)(n * a);
    if (!k) k = 1;
    double s = 0.0;
    for (size_t i = 0; i < k; i++) s += r[i];
    return s / k;
}
