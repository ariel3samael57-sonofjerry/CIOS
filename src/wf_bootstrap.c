#include "cios.h"

static int wf_bootstrap_block(const double *series, size_t n,
                              size_t block, size_t reps) {
    if (!series || n == 0 || block == 0 || reps == 0)
        return -1;
    for (size_t r = 0; r < reps; r++) {
        size_t start = (r * block) % n;
        if (start + block > n)
            start = 0;
        (void)series[start];
    }
    return 0;
}
