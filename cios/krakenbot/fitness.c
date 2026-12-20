#include <math.h>
#include <stdint.h>

typedef struct {
    double total_return;
    double max_drawdown;
    double sharpe_ratio;
} Metrics;

typedef struct {
    double w_return;
    double w_sharpe;
    double w_drawdown;
} Weights;

double compute_fitness(const Metrics *m, const Weights *w) {
    if (!m || !w) return 0.0;

    double f_return = m->total_return;
    double f_sharpe = m->sharpe_ratio;
    
    /* Drawdown penalty: exponential decay based on max drawdown magnitude */
    /* max_drawdown is expected to be negative (e.g., -0.2 for 20% drawdown) */
    double dd_penalty = exp(2.0 * m->max_drawdown); 

    return w->w_return * f_return + 
           w->w_sharpe * f_sharpe + 
           w->w_drawdown * dd_penalty;
}

/* Test helper: verify penalty reduces fitness for high drawdown */
int test_fitness_drawdown_penalty(void) {
    Weights w = {1.0, 1.0, 1.0};
    
    Metrics low_dd = {1.0, -0.05, 1.5};
    Metrics high_dd = {1.0, -0.50, 1.5};

    double f_low = compute_fitness(&low_dd, &w);
    double f_high = compute_fitness(&high_dd, &w);

    /* High drawdown must result in lower fitness */
    if (f_high >= f_low) return 1;

    /* Verify penalty is non-linear (exponential) */
    double expected_low_penalty = exp(2.0 * -0.05);
    double expected_high_penalty = exp(2.0 * -0.50);
    
    return (f_low - (1.0 + 1.5 + expected_low_penalty) > 0.001 || 
            f_low - (1.0 + 1.5 + expected_low_penalty) < -0.001) ? 1 : 0;
}
