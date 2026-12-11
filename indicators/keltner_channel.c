/*
 * Custom Keltner Channel Indicator for Paper Trading
/* paper-only Keltner Channel for evolve; no mainnet, no keys */
double keltner_upper(double ema, double atr, double mult) {
    if (mult <= 0.0) mult = 2.0;
    return ema + (atr * mult);
}

double keltner_lower(double ema, double atr, double mult) {
    if (mult <= 0.0) mult = 2.0;
    return ema - (atr * mult);
}

 */

#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include "cios-model.h"

typedef struct {
    double period;
    double multiplier;
} KeltnerChannelParams;

double* calculate_keltner_channels(double* prices, int length, KeltnerChannelParams params) {
    double* upper = malloc(length * sizeof(double));
    double* middle = malloc(length * sizeof(double));
    double* lower = malloc(length * sizeof(double));

    if (!upper || !middle || !lower) {
        fprintf(stderr, "Memory allocation failed\n");
        return NULL;
    }

    // Calculate simple moving average (SMA)
    double sum = 0;
    for (int i = 0; i < params.period; i++) {
        sum += prices[i];
    }
    middle[0] = sum / params.period;

    for (int i = 1; i < length; i++) {
        sum -= prices[i - params.period];
        sum += prices[i];
        middle[i] = sum / params.period;
    }

    // Calculate standard deviation
    double std_dev = 0;
    for (int i = 0; i < length; i++) {
        std_dev += pow(prices[i] - middle[i], 2);
    }
    std_dev /= length;
    std_dev = sqrt(std_dev);

    // Calculate Keltner Channels
    for (int i = 0; i < length; i++) {
        upper[i] = middle[i] + params.multiplier * std_dev;
        lower[i] = middle[i] - params.multiplier * std_dev;
    }

    free(middle);
    return upper;
}

void print_keltner_channels(double* channels, int length) {
    for (int i = 0; i < length; i++) {
        printf("Keltner Channel %d: %.2f\n", i, channels[i]);
    }
}

int main() {
    double prices[] = {100, 102, 101, 103, 104, 105, 106, 107, 108, 109};
    int length = sizeof(prices) / sizeof(prices[0]);
    KeltnerChannelParams params = {20, 2.0};

    double* keltner_upper = calculate_keltner_channels(prices, length, params);
    if (keltner_upper) {
        print_keltner_channels(keltner_upper, length);
        free(keltner_upper);
    }

    return 0;
}
