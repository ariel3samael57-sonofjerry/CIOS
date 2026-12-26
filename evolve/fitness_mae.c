#include <stddef.h>

double cios_fitness_mae(const double *equity, size_t n) {
    if (!equity || n < 2) return 0.0;
    double peak = equity[0];
    double mae = 0.0;
    for (size_t i = 1; i < n; ++i) {
        if (equity[i] > peak) peak = equity[i];
        double draw = peak - equity[i];
        if (draw > mae) mae = draw;
    }
    return mae;
}
