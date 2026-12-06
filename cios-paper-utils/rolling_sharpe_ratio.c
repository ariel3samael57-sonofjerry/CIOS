/*
 * Copyright (c) 2023 Your Company Name. All rights reserved.
 *
 * This software is provided "as is" without warranty of any kind,
 * express or implied, including but not limited to the warranties
 * of merchantability, fitness for a particular purpose and
 * noninfringement. In no event shall the authors or copyright holders
 * be liable for any claim, damages or other liability, whether in an
 * action of contract, tort or otherwise, arising from, out of or in
 * connection with the software or the use or other dealings in the
 * software.
 */

#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include "cios-model.h"

double calculate_rolling_sharpe_ratio(double* returns, int window_size, double risk_free_rate) {
    if (window_size <= 0 || returns == NULL) {
        return NAN;
    }

    double sum_returns = 0.0;
    double sum_squared_returns = 0.0;
    for (int i = 0; i < window_size; i++) {
        sum_returns += returns[i];
        sum_squared_returns += returns[i] * returns[i];
    }

    double mean_return = sum_returns / window_size;
    double variance = (sum_squared_returns / window_size) - (mean_return * mean_return);
    double std_deviation = sqrt(variance);

    return (mean_return - risk_free_rate) / std_deviation;
}

void print_rolling_sharpe_ratios(double* returns, int total_days, int window_size, double risk_free_rate) {
    if (returns == NULL || total_days <= 0 || window_size <= 0) {
        printf("Invalid input.\n");
        return;
    }

    for (int i = window_size - 1; i < total_days; i++) {
        double sharpe_ratio = calculate_rolling_sharpe_ratio(returns + i - window_size + 1, window_size, risk_free_rate);
        printf("Day %d: Rolling Sharpe Ratio = %.4f\n", i + 1, sharpe_ratio);
    }
}
