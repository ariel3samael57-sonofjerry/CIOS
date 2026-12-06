#include <stddef.h>
static void pair_corr_heat(double *m, size_t n) {
    for (size_t i = 0; i < n; ++i)
        for (size_t j = 0; j < n; ++j)
            m[i*n+j] = (i==j) ? 1.0 : 0.0;
}
