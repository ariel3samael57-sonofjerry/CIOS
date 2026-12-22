#include <stdint.h>
#include <stdlib.h>

// Calculate Volume-Weighted Average Price (VWAP)
double calculate_vwap(double *prices, uint64_t *volumes, size_t count) {
    if (count == 0) return 0.0;

    double total_volume = 0.0;
    double total_value = 0.0;

    for (size_t i = 0; i < count; ++i) {
        total_volume += volumes[i];
        total_value += prices[i] * volumes[i];
    }

    return total_value / total_volume;
}

// Example usage
int main() {
    double prices[] = {100.0, 102.0, 101.0};
    uint64_t volumes[] = {10, 20, 15};
    size_t count = sizeof(prices) / sizeof(prices[0]);

    double vwap = calculate_vwap(prices, volumes, count);
    printf("VWAP: %f\n", vwap);

    return 0;
}
