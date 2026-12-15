#include <math.h>

double cios_ulcer_index(const double *equity, int n) {
    if (n <= 0) return 0.0;
    double peak = equity[0];
    double sum_sq = 0.0;
    for (int i = 0; i < n; i++) {
        if (equity[i] > peak) peak = equity[i];
        double dd = (peak - equity[i]) / peak;
        sum_sq += dd * dd;
    }
    return sqrt(sum_sq / n);
}
