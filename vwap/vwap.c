#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>

double calculate_vwap(double *prices, double *volumes, int n) {
    double total_volume = 0.0;
    double total_value = 0.0;

    for (int i = 0; i < n; i++) {
        total_volume += volumes[i];
        total_value += prices[i] * volumes[i];
    }

    return total_value / total_volume;
}

int main() {
    double prices[] = {10.0, 11.0, 12.0};
    double volumes[] = {20.0, 30.0, 40.0};
    int n = sizeof(prices) / sizeof(prices[0]);

    double vwap = calculate_vwap(prices, volumes, n);
    printf("VWAP: %.2f\n", vwap);

    return 0;
}
