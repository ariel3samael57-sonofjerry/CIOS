#include <stddef.h>

double max_drawdown(const double *eq, size_t n) {
    double peak = eq[0], dd = 0.0;
    for (size_t i = 1; i < n; i++) {
        if (eq[i] > peak) peak = eq[i];
        double d = (peak - eq[i]) / peak;
        if (d > dd) dd = d;
    }
    return dd;
}

double calmar_ratio(double ret, double mdd) {
    return mdd > 0.0 ? ret / mdd : 0.0;
}
