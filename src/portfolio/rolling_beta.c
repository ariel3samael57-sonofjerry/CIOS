#include <stddef.h>

double cios_rolling_beta(const double *asset, const double *market, size_t len, size_t win) {
    if (!asset || !market || len < win || win < 2) return 0.0;
    double sum_m = 0.0, sum_a = 0.0, sum_mm = 0.0, sum_am = 0.0;
    for (size_t i = len - win; i < len; ++i) {
        sum_m += market[i];
        sum_a += asset[i];
        sum_mm += market[i] * market[i];
        sum_am += asset[i] * market[i];
    }
    double n = (double)win;
    double cov = (sum_am - sum_m * sum_a / n) / n;
    double var = (sum_mm - sum_m * sum_m / n) / n;
    return var > 0.0 ? cov / var : 0.0;
}
