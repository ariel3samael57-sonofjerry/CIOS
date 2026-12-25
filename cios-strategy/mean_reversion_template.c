#include <stdio.h>

// Define the Mean Reversion Strategy Template
typedef struct {
    double short_window;
    double long_window;
} MeanReversionStrategy;

// Initialize the Mean Reversion Strategy
void init_mean_reversion_strategy(MeanReversionStrategy *strategy, double short_window, double long_window) {
    strategy->short_window = short_window;
    strategy->long_window = long_window;
}

// Calculate the moving average of prices over a given window
double calculate_moving_average(double prices[], int length, int window) {
    double sum = 0.0;
    for (int i = 0; i < window && i < length; i++) {
        sum += prices[i];
    }
    return sum / window;
}

// Execute the Mean Reversion Strategy
void execute_mean_reversion_strategy(MeanReversionStrategy *strategy, double prices[], int length) {
    double short_ma = calculate_moving_average(prices, length, (int)strategy->short_window);
    double long_ma = calculate_moving_average(prices, length, (int)strategy->long_window);

    if (short_ma > long_ma) {
        printf("Buy signal\n");
    } else if (short_ma < long_ma) {
        printf("Sell signal\n");
    } else {
        printf("Hold position\n");
    }
}
