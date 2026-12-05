#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// Mock functions for testing
double mock_get_price() {
    return 100.0;
}

void mock_set_stop_loss(double price) {
    printf("Setting stop loss to %f\n", price);
}

// Function under test
void atr_trailing_stop(double high, double low, double close, double previous_stop_loss) {
    double atr = (high - low) / 14.0; // Simplified ATR calculation
    double new_stop_loss = close - atr;

    if (new_stop_loss > previous_stop_loss) {
        mock_set_stop_loss(new_stop_loss);
    }
}

int main() {
    // Test case 1: Initial stop loss set
    atr_trailing_stop(105.0, 95.0, 100.0, 0.0);
    // Expected output: Setting stop loss to 95.0

    // Test case 2: Stop loss unchanged
    atr_trailing_stop(105.0, 95.0, 98.0, 95.0);
    // Expected output: Setting stop loss to 95.0

    // Test case 3: New stop loss lower than previous
    atr_trailing_stop(105.0, 95.0, 92.0, 95.0);
    // Expected output: Setting stop loss to 92.0

    return 0;
}
