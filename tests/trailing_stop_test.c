#include <stdio.h>
#include <stdlib.h>
#include "atr_trailing_stop.h"

void test_atr_trailing_stop() {
    // Mock data setup
    double prices[] = {100.0, 102.0, 98.0, 101.0, 103.0};
    int price_count = sizeof(prices) / sizeof(prices[0]);
    double initial_stop_loss = 95.0;
    double atr_multiplier = 2.0;

    // Calculate trailing stop
    double final_stop_loss = calculate_atr_trailing_stop(prices, price_count, initial_stop_loss, atr_multiplier);

    // Expected result calculation
    double expected_final_stop_loss = 95.0 + (103.0 - 95.0) * atr_multiplier;

    // Check if the calculated stop loss matches the expected value
    if (final_stop_loss == expected_final_stop_loss) {
        printf("Test passed.\n");
    } else {
        printf("Test failed. Expected %f, got %f\n", expected_final_stop_loss, final_stop_loss);
    }
}

int main() {
    test_atr_trailing_stop();
    return 0;
}
