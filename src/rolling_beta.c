#include <stddef.h>

double cios_rolling_beta(const double *asset, const double *market, size_t len) {
    if (len < 20) return 0.0;
    double sum_a = 0.0, sum_m = 0.0, sum_am = 0.0, sum_mm = 0.0;
    for (size_t i = len - 20; i < len; ++i) {
        sum_a += asset[i];
        sum_m += market[i];
        sum_am += asset[i] * market[i];
        sum_mm += market[i] * market[i];
    }
    double mean_a = sum_a / 20.0;
    double mean_m = sum_m / 20.0;
    double cov = sum_am / 20.0 - mean_a * mean_m;
    double var = sum_mm / 20.0 - mean_m * mean_m;
    if (var == 0.0) return 0.0;
    return cov / var;
}
