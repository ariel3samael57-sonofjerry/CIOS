#include <stdio.h>
#include "garch_estimator.h"

void test_zero_variance_input() {
    double input[] = {0.0, 0.0, 0.0};
    double result = garch_estimate_volatility(input, 3);
    if (result != 0.0) {
        printf("Test failed: Expected 0.0, got %f\n", result);
    } else {
        printf("Test passed: Zero variance input correctly estimated as 0.0\n");
    }
}

void test_spike_input() {
    double input[] = {1.0, -1.0, 1.0};
    double result = garch_estimate_volatility(input, 3);
    if (result <= 0.0) {
        printf("Test failed: Expected positive value, got %f\n", result);
    } else {
        printf("Test passed: Spike input correctly estimated as positive\n");
    }
}

int main() {
    test_zero_variance_input();
    test_spike_input();
    return 0;
}
