#include <stdio.h>
#include <stdlib.h>

// Function to calculate Volume Weighted Average Price (VWAP)
double calculate_vwap(double *prices, double *volumes, int count) {
    if (count == 0) return 0.0;

    double total_volume = 0.0;
    double total_value = 0.0;

    for (int i = 0; i < count; i++) {
        total_volume += volumes[i];
        total_value += prices[i] * volumes[i];
    }

    return total_value / total_volume;
}

// Example usage of the VWAP function
int main() {
    double prices[] = {100.5, 101.2, 102.3};
    double volumes[] = {10, 20, 30};
    int count = sizeof(prices) / sizeof(prices[0]);

    double vwap = calculate_vwap(prices, volumes, count);
    printf("Volume Weighted Average Price: %.2f\n", vwap);

    return 0;
}
