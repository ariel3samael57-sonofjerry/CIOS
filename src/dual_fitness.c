/* Dual-regime fitness weighting implementation */
/* SPDX-License-Identifier: MIT */

#include "dual_fitness.h"

double dual_fitness(double base, double penalty, int regime) {
    /* Regime A: emphasize base (60%) and penalty (40%) */
    if (regime == 0) {
        return base * 0.6 + penalty * 0.4;
    }
    /* Regime B: emphasize penalty (70%) and base (30%) */
    return base * 0.3 + penalty * 0.7;
}
