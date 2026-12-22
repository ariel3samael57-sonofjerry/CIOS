/*
 * Commodity Channel Index (CCI) Indicator Implementation
 *
 * This implementation is intended for paper-only signals and testing purposes.
 * It should not be used in production environments.
 */

#include <stdio.h>
#include <stdlib.h>
#include <math.h>

// Function to calculate the Commodity Channel Index (CCI)
double calculate_cci(double* prices, int period, int current_index) {
    if (current_index < period) {
        return NAN;
    }

    double sum = 0.0;
    double mean = 0.0;
    double deviation = 0.0;

    // Calculate the sum of the prices over the period
    for (int i = current_index - period + 1; i <= current_index; i++) {
        sum += prices[i];
    }

    // Calculate the mean price
    mean = sum / period;

    // Calculate the sum of the absolute deviations from the mean
    for (int i = current_index - period + 1; i <= current_index; i++) {
        deviation += fabs(prices[i] - mean);
    }

    // Calculate the average deviation
    double avg_deviation = deviation / period;

    // Calculate the Commodity Channel Index
    double cci = (prices[current_index] - mean) / (avg_deviation * 0.015);

    return cci;
}

// Example usage
int main() {
    double prices[] = {100.0, 102.0, 101.0, 103.0, 104.0, 105.0, 106.0};
    int period = 5;
    int current_index = 6;

    double cci = calculate_cci(prices, period, current_index);
    printf("Commodity Channel Index: %f\n", cci);

    return 0;
}
