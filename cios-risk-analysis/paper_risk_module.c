#include <stdio.h>

// Function to calculate maximum adverse excursion
int max_adverse_excursion(int *values, int size) {
    if (size <= 0) return 0;
    int max_excursion = 0;
    int current_value = values[0];
    for (int i = 1; i < size; i++) {
        int difference = current_value - values[i];
        if (difference > max_excursion) {
            max_excursion = difference;
        }
        current_value = values[i];
    }
    return max_excursion;
}

// Example usage of the function
int main() {
    int prices[] = {100, 95, 105, 90, 110};
    int size = sizeof(prices) / sizeof(prices[0]);
    int result = max_adverse_excursion(prices, size);
    printf("Maximum Adverse Excursion: %d\n", result);
    return 0;
}
