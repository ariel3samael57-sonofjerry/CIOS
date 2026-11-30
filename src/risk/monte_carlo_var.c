/*
 * Copyright (c) 2023 Your Company Name
 *
 * Permission is hereby granted, free of charge, to any person obtaining a copy
 * of this software and associated documentation files (the "Software"), to deal
 * in the Software without restriction, including without limitation the rights
 * to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
 * copies of the Software, and to permit persons to whom the Software is
 * furnished to do so, subject to the following conditions:
 *
 * The above copyright notice and this permission notice shall be included in all
 * copies or substantial portions of the Software.
 *
 * THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
 * IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
 * FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
 * AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
 * LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
 * OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
 * SOFTWARE.
 */

#include <stdio.h>
#include <stdlib.h>
#include <time.h>

#define NUM_SIMULATIONS 10000
#define CONFIDENCE_LEVEL 95

double calculate_monte_carlo_var(double* returns, int num_returns) {
    double sum = 0;
    for (int i = 0; i < num_returns; i++) {
        sum += returns[i];
    }
    double mean = sum / num_returns;

    double variance_sum = 0;
    for (int i = 0; i < num_returns; i++) {
        variance_sum += pow(returns[i] - mean, 2);
    }
    double variance = variance_sum / num_returns;

    double std_dev = sqrt(variance);
    double z_score = (100 - CONFIDENCE_LEVEL) / 2 * 1.96;
    double var = mean - z_score * std_dev;

    return var;
}

void monte_carlo_var_simulation() {
    srand(time(NULL));

    double returns[NUM_SIMULATIONS];
    for (int i = 0; i < NUM_SIMULATIONS; i++) {
        returns[i] = ((double)rand() / RAND_MAX) * 2 - 1; // Random value between -1 and 1
    }

    double var = calculate_monte_carlo_var(returns, NUM_SIMULATIONS);
    printf("Monte Carlo VaR at %d%% confidence level: %.2f\n", CONFIDENCE_LEVEL, var);
}
