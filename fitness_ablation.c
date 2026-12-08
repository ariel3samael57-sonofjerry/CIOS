#include <stdint.h>

/* paper-only ablation: profit_factor vs max_drawdown */
double fitness_ablate(double pf, double dd) {
    if (dd <= 0.0) return pf;
    return pf / (1.0 + dd);
}
