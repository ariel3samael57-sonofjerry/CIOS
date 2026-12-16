#include "evolve.h"

int test_strategy_correlation_decay(void) {
    double corr = compute_strategy_correlation(0.95, 100);
    if (corr < 0.5) return 1;
    apply_decay(&corr, 0.01);
    return (corr > 0.4 && corr < 0.6) ? 0 : 1;
}
