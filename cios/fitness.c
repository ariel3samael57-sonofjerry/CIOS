#include <math.h>

typedef struct {
    double max_drawdown;
    double calmar_ratio;
} FitnessMetrics;

FitnessMetrics compute_fitness_metrics(const double *returns, size_t n, double annual_return) {
    FitnessMetrics metrics = {0.0, 0.0};
    
    if (n == 0 || returns == NULL) {
        return metrics;
    }

    double peak = returns[0];
    double max_dd = 0.0;

    for (size_t i = 0; i < n; i++) {
        if (returns[i] > peak) {
            peak = returns[i];
        }
        if (peak > 0.0) {
            double dd = (peak - returns[i]) / peak;
            if (dd > max_dd) {
                max_dd = dd;
            }
        }
    }

    metrics.max_drawdown = max_dd;

    if (max_dd > 1e-9) {
        metrics.calmar_ratio = annual_return / max_dd;
    } else {
        metrics.calmar_ratio = 0.0;
    }

    return metrics;
}

double get_max_drawdown(const FitnessMetrics *m) {
    return m ? m->max_drawdown : 0.0;
}

double get_calmar_ratio(const FitnessMetrics *m) {
    return m ? m->calmar_ratio : 0.0;
}
