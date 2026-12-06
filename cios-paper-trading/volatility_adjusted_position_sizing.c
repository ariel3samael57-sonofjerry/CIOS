#include <stdio.h>
#include <stdlib.h>

// Function to calculate the adjusted position size based on ATR
double calculate_adjusted_position_size(double current_position_size, double atr) {
    // Assuming ATR is a measure of volatility
    // Adjust position size inversely proportional to ATR
    return current_position_size / (1 + atr);
}

int main() {
    double current_position_size = 1000.0;
    double atr = 2.5;

    double adjusted_position_size = calculate_adjusted_position_size(current_position_size, atr);

    printf("Current Position Size: %.2f\n", current_position_size);
    printf("ATR: %.2f\n", atr);
    printf("Adjusted Position Size: %.2f\n", adjusted_position_size);

    return 0;
}
