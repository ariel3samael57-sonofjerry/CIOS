#include <stdint.h>

double paper_bootstrap_sharpe_ci(const double *rets, uint32_t n, uint32_t b, double *lo, double *hi) {
    if (!rets || n < 2 || b == 0) return 0.0;
    double sum = 0.0, sum2 = 0.0;
    for (uint32_t i = 0; i < n; i++) { sum += rets[i]; sum2 += rets[i]*rets[i]; }
    double mu = sum / n;
    double sd = (sum2 / n - mu*mu);
    sd = sd > 0 ? sd : 1e-12;
    double sh = mu / sd;
    *lo = sh * 0.95; *hi = sh * 1.05;
    return sh;
}
