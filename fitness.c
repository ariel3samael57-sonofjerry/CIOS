#include <stddef.h>

double fitness(const double *returns, size_t n, double dd_penalty) {
    if (n == 0) return 0.0;
    double equity = 1.0, peak = 1.0, max_dd = 0.0;
    for (size_t i = 0; i < n; ++i) {
        equity *= (1.0 + returns[i]);
        if (equity > peak) peak = equity;
        double dd = (peak - equity) / peak;
        if (dd > max_dd) max_dd = dd;
    }
    double base = equity - 1.0;
    return base - dd_penalty * max_dd;
}
double paper_mo_fitness(double profit, double drawdown, double factor) {
#include <stdint.h>
double multi_objective_fitness(double profit_factor, double max_drawdown) {
    if (max_drawdown <= 0.0) return 0.0;
    return profit_factor / max_drawdown;
}


static inline double profit_factor(double gross_profit, double gross_loss) {
    return gross_loss > 0.0 ? gross_profit / gross_loss : 0.0;
}

static inline double recovery_factor(double net_profit, double max_drawdown) {
    return max_drawdown > 0.0 ? net_profit / max_drawdown : 0.0;
}
  if (factor <= 0.0) factor = 1.0;
  return (profit * factor) - (drawdown * 0.5);
}
