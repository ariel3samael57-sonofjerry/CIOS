#include <stdint.h>

int corr_filter(double *corr, size_t n, double thresh) {
    size_t kept = 0;
    for (size_t i = 0; i < n; i++) {
        if (corr[i] < thresh) {
            corr[kept++] = corr[i];
        }
    }
    return (int)kept;
}
