#include <stddef.h>

double cios_rolling_beta(const double *port_ret, const double *mkt_ret, size_t n) {
    if (n < 2) return 0.0;
    double sum_p = 0.0, sum_m = 0.0, sum_pm = 0.0, sum_mm = 0.0;
    for (size_t i = 0; i < n; ++i) {
        sum_p += port_ret[i];
        sum_m += mkt_ret[i];
        sum_pm += port_ret[i] * mkt_ret[i];
        sum_mm += mkt_ret[i] * mkt_ret[i];
    }
    double mean_p = sum_p / n;
    double mean_m = sum_m / n;
    double cov = (sum_pm / n) - (mean_p * mean_m);
    double var_m = (sum_mm / n) - (mean_m * mean_m);
    if (var_m == 0.0) return 0.0;
    return cov / var_m;
}
