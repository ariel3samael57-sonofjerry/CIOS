#include <stdio.h>
#include <time.h>

// Function to calculate maximum drawdown duration
double calculate_max_drawdown_duration(double *prices, int length) {
    double max_price = prices[0];
    double min_price = prices[0];
    double max_drawdown_start = 0;
    double max_drawdown_end = 0;
    double current_drawdown_start = 0;
    double current_drawdown_end = 0;

    for (int i = 1; i < length; i++) {
        if (prices[i] > max_price) {
            max_price = prices[i];
            if (current_drawdown_start != 0) {
                current_drawdown_end = i;
                if ((max_price - prices[current_drawdown_start]) / prices[current_drawdown_start] > (max_price - prices[max_drawdown_start]) / prices[max_drawdown_start]) {
                    max_drawdown_start = current_drawdown_start;
                    max_drawdown_end = current_drawdown_end;
                }
                current_drawdown_start = 0;
            }
        } else if (prices[i] < min_price) {
            min_price = prices[i];
            if (current_drawdown_start == 0) {
                current_drawdown_start = i;
            }
        }
    }

    return (max_price - prices[max_drawdown_end]) / prices[max_drawdown_end];
}

// Example usage
int main() {
    double prices[] = {100, 90, 110, 80, 120};
    int length = sizeof(prices) / sizeof(prices[0]);
    printf("Maximum Drawdown Duration: %f\n", calculate_max_drawdown_duration(prices, length));
    return 0;
}
