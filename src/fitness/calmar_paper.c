#include <stddef.h>

double calmar_paper(const double *ret, size_t n, double max_dd) {
    if (n == 0 || max_dd <= 0.0) return 0.0;
    double sum = 0.0;
    for (size_t i = 0; i < n; i++) sum += ret[i];
    return sum / max_dd;
}
