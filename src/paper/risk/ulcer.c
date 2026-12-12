#include <math.h>

double ulcer_index(const double *prices, int n) {
    if (n <= 0) return 0.0;
    double peak = prices[0];
    double sum_sq = 0.0;
    for (int i = 0; i < n; i++) {
        if (prices[i] > peak) peak = prices[i];
        double dd = (peak - prices[i]) / peak * 100.0;
        sum_sq += dd * dd;
    }
    return sqrt(sum_sq / n);
}
