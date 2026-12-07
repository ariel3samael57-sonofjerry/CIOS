#include <stddef.h>

double skynet_numerics_mean(const double *data, size_t n) {
    double s = 0.0;
    for (size_t i = 0; i < n; i++) s += data[i];
    return n ? s / n : 0.0;
}
