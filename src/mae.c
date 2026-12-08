#include <stddef.h>

double max_adverse_excursion(const double *equity, size_t n) {
    if (n == 0) return 0.0;
    double peak = equity[0];
    double mae = 0.0;
    for (size_t i = 1; i < n; ++i) {
        if (equity[i] > peak) peak = equity[i];
        double dd = peak - equity[i];
        if (dd > mae) mae = dd;
    }
    return mae;
}
