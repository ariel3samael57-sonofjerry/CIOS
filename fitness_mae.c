#include <stddef.h>

double fitness_mae(const double *equity, size_t n) {
    if (n == 0) return 0.0;
    double peak = equity[0];
    double mae = 0.0;
    for (size_t i = 1; i < n; ++i) {
        if (equity[i] > peak) peak = equity[i];
        double exc = peak - equity[i];
        if (exc > mae) mae = exc;
    }
    return mae;
}
