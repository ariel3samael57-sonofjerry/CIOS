#include <stddef.h>

double paper_fitness(const double *equity, size_t n, double max_dd_limit) {
    if (n == 0) return 0.0;
    double peak = equity[0];
    double max_dd = 0.0;
    for (size_t i = 1; i < n; ++i) {
        if (equity[i] > peak) peak = equity[i];
        double dd = (peak - equity[i]) / peak;
        if (dd > max_dd) max_dd = dd;
    }
    if (max_dd > max_dd_limit) return 0.0;
    return equity[n-1] / equity[0] - 1.0;
}
#include <stdint.h>

double profit_factor(double gross_profit, double gross_loss) {
    return gross_loss > 0.0 ? gross_profit / gross_loss : 0.0;
}

double recovery_factor(double net_profit, double max_drawdown) {
    return max_drawdown > 0.0 ? net_profit / max_drawdown : 0.0;
}
