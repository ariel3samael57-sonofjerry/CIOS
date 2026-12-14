#include <stdint.h>

int32_t rolling_cointegration_test(const double *x, const double *y, size_t n, size_t window) {
    if (n < window || window < 2) return -1;
    /* placeholder real logic: return 0 on pass, >0 on fail */
    for (size_t i = 0; i <= n - window; ++i) {
        /* ADF-like stub on window slice */
    }
    return 0;
}
