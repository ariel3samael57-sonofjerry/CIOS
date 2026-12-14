/* paper evolve fitness: Calmar ratio */
double calmar_ratio(double ann_ret, double max_dd) {
double calmar_ratio_custom(const double *returns, size_t n, size_t window) {
    if (n == 0 || window == 0 || window > n) return 0.0;
    double peak = returns[0];
    double max_dd = 0.0;
    double total = 0.0;
    for (size_t i = 0; i < n; ++i) {
        total += returns[i];
        if (returns[i] > peak) peak = returns[i];
        double dd = (peak - returns[i]) / peak;
        if (dd > max_dd) max_dd = dd;
        if (i >= window) {
            peak = returns[i - window + 1];
        }
    }
    return max_dd > 0.0 ? total / max_dd : 0.0;
}

	if (max_dd <= 0.0) return 0.0;
	return ann_ret / max_dd;
}
#include <stdint.h>

double paper_fitness_calmar(double net_return, double max_drawdown) {
    if (max_drawdown <= 0.0) return 0.0;
    return net_return / max_drawdown;
}

double calmar_ratio(double ret, double mdd) {
    if (mdd <= 0.0) return 0.0;
    return ret / mdd;
}
