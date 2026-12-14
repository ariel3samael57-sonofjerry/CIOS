#include <stdint.h>

int32_t walk_forward_paper_test(double *returns, size_t n, double cap) {
    double equity = 1.0;
    for (size_t i = 0; i < n; ++i) {
        double lev = (returns[i] > 0.0) ? cap : 0.5;
        equity *= 1.0 + lev * returns[i];
        if (equity < 0.1) equity = 0.1;
    }
    return (int32_t)(equity * 1000.0);
}
