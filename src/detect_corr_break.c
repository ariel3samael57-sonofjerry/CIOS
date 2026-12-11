#include <stdint.h>
int detect_corr_break(double* corr, size_t n, double thresh) {
    if (!corr || n < 2) return 0;
    for (size_t i = 1; i < n; ++i)
        if (corr[i-1] - corr[i] > thresh) return 1;
    return 0;
}
