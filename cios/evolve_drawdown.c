#include <math.h>
#include <stdbool.h>

typedef struct {
    double max_drawdown;
    double threshold;
    double penalty_factor;
} DrawdownConfig;

typedef struct {
    double raw_fitness;
    double max_drawdown;
} StrategyMetrics;

double cios_evolve_fitness(const StrategyMetrics *m, const DrawdownConfig *cfg) {
    if (m == NULL || cfg == NULL) {
        return 0.0;
    }

    double fitness = m->raw_fitness;

    if (m->max_drawdown > cfg->threshold) {
        double excess = m->max_drawdown - cfg->threshold;
        double penalty = excess * cfg->penalty_factor;
        fitness -= penalty;

        if (fitness < 0.0) {
            fitness = 0.0;
        }
    }

    return fitness;
}

bool cios_drawdown_exceeds_threshold(const StrategyMetrics *m, const DrawdownConfig *cfg) {
    if (m == NULL || cfg == NULL) {
        return false;
    }
    return m->max_drawdown > cfg->threshold;
}

double cios_max_drawdown_from_equity(const double *equity, size_t n) {
    if (equity == NULL || n == 0) {
        return 0.0;
    }
    double peak = equity[0];
    double max_dd = 0.0;
    for (size_t i = 1; i < n; i++) {
        if (equity[i] > peak) {
            peak = equity[i];
        }
        if (peak > 0.0) {
            double dd = (peak - equity[i]) / peak;
            if (dd > max_dd) {
                max_dd = dd;
            }
        }
    }
    return max_dd;
}
