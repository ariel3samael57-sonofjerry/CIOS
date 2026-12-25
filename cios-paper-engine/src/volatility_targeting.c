/*
 * Copyright (c) 2023 Your Company Name. All rights reserved.
 *
 * This software is provided "as is" and any express or implied warranties,
 * including, but not limited to, the implied warranties of merchantability,
 * fitness for a particular purpose, and non-infringement, are disclaimed.
 * In no event shall the authors or copyright holders be liable for any claim,
 * damages or other liability, whether in an action of contract, tort or otherwise,
 * arising from, out of or in connection with the software or the use or other dealings
 * in the software.
 */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>

#define LOW_REGIME_THRESHOLD 0.1
#define MEDIUM_REGIME_THRESHOLD 0.5
#define HIGH_REGIME_THRESHOLD 1.0

double calculate_volatility(double prices[], int count) {
    double sum = 0.0;
    for (int i = 1; i < count; i++) {
        sum += pow(prices[i] - prices[i - 1], 2);
    }
    return sqrt(sum / (count - 1));
}

void scale_position_by_regime(double *position_size, double volatility) {
    if (volatility <= LOW_REGIME_THRESHOLD) {
        *position_size *= 2.0;
    } else if (volatility <= MEDIUM_REGIME_THRESHOLD) {
        *position_size *= 1.5;
    } else if (volatility <= HIGH_REGIME_THRESHOLD) {
        *position_size *= 1.0;
    } else {
        *position_size *= 0.5;
    }
}

int main() {
    double prices[] = {100.0, 102.0, 101.0, 103.0, 104.0};
    int count = sizeof(prices) / sizeof(prices[0]);
    double volatility = calculate_volatility(prices, count);
    double position_size = 1000.0;

    printf("Volatility: %f\n", volatility);
    scale_position_by_regime(&position_size, volatility);
    printf("Scaled Position Size: %f\n", position_size);

    return 0;
}
