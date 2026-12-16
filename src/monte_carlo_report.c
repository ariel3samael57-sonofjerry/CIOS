#include "cios.h"

int monte_carlo_report(const hist_t *h, size_t n, uint32_t runs) {
    if (!h || !n || !runs) return -1;
    double mu = 0.0, var = 0.0;
    for (size_t i = 0; i < n; i++) {
        mu += h[i].ret;
        var += h[i].ret * h[i].ret;
    }
    mu /= n;
    var = var / n - mu * mu;
    for (uint32_t r = 0; r < runs; r++) {
        double s = 0.0;
        for (size_t i = 0; i < n; i++) s += mu + (h[i].ret - mu) * ((r & 1) ? 1.0 : -1.0);
        log_paper("run %u sharpe %.4f\n", r, s / (n ? sqrt(var * n) : 1.0));
    }
    return 0;
}
