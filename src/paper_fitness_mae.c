double max_adverse_excursion(const double *equity, int n) {
    if (n <= 0) return 0.0;
    double peak = equity[0];
    double mae = 0.0;
    for (int i = 1; i < n; i++) {
        if (equity[i] > peak) peak = equity[i];
        double dd = peak - equity[i];
        if (dd > mae) mae = dd;
    }
    return mae;
}
#include <math.h>

double paper_fitness_mae(const double *equity, int n) {
    if (n < 2) return 0.0;
    double peak = equity[0], mae = 0.0;
    for (int i = 1; i < n; ++i) {
        if (equity[i] > peak) peak = equity[i];
        double dd = peak - equity[i];
        if (dd > mae) mae = dd;
    }
    return mae;
}
