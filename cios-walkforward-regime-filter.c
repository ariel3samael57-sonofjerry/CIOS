#include <stdio.h>
#include <stdlib.h>

// Function to calculate realized variance
double calculate_realized_variance(double prices[], int length) {
    double sum = 0.0;
    for (int i = 0; i < length; i++) {
        sum += prices[i];
    }
    double mean = sum / length;

    double var = 0.0;
    for (int i = 0; i < length; i++) {
        var += (prices[i] - mean) * (prices[i] - mean);
    }
    return var / length;
}

// Function to filter regimes based on realized variance
void filter_regimes(double prices[], int length, double threshold) {
    double realized_var = calculate_realized_variance(prices, length);
    if (realized_var > threshold) {
        printf("Regime detected at high variance.\n");
    } else {
        printf("No significant regime detected.\n");
    }
}

int main() {
    double prices[] = {100.0, 102.0, 101.0, 103.0, 104.0};
    int length = sizeof(prices) / sizeof(prices[0]);
    double threshold = 1.0;

    filter_regimes(prices, length, threshold);

    return 0;
}
