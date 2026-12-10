#include <stdint.h>

double paper_fitness_regime_weight(double base, double regime, double cfg_weight) {
    if (cfg_weight < 0.0) cfg_weight = 0.0;
    if (cfg_weight > 1.0) cfg_weight = 1.0;
    return base * (1.0 + regime * cfg_weight);
}
