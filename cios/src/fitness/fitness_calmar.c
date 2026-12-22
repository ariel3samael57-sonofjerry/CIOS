/*
 * Copyright (c) 2023 Your Company Name. All rights reserved.
 *
 * This software may be modified and distributed under the terms
 * of the MIT license. See the LICENSE file for details.
 */

#include "fitness.h"
#include <math.h>

double fitness_calmar_ratio(double returns[], int n) {
    if (n <= 0) return 0.0;

    double max_drawdown = 0.0;
    double current_value = 1.0;
    double peak_value = 1.0;

    for (int i = 0; i < n; i++) {
        current_value *= (1 + returns[i]);
        if (current_value > peak_value) {
            peak_value = current_value;
        }
        double drawdown = (peak_value - current_value) / peak_value;
        if (drawdown > max_drawdown) {
            max_drawdown = drawdown;
        }
    }

    return current_value / (1 + max_drawdown);
}

double fitness_calmar(const Portfolio* portfolio) {
    double returns[portfolio->num_days];
    for (int i = 0; i < portfolio->num_days; i++) {
        returns[i] = portfolio->returns[i];
    }
    return fitness_calmar_ratio(returns, portfolio->num_days);
}
