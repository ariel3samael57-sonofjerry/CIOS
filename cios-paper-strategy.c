#include <stdio.h>
#include <stdlib.h>

// Function to simulate walk-forward optimization with volume filter
void optimize_paper_strategy(double *prices, int length) {
    if (length <= 0) {
        printf("Error: Invalid input length\n");
        return;
    }

    double max_profit = 0.0;
    int buy_index = -1, sell_index = -1;

    for (int i = 0; i < length - 1; i++) {
        for (int j = i + 1; j < length; j++) {
            double profit = prices[j] - prices[i];
            if (profit > max_profit && prices[i] < prices[j]) {
                max_profit = profit;
                buy_index = i;
                sell_index = j;
            }
        }
    }

    if (max_profit > 0) {
        printf("Buy at day %d, Sell at day %d, Profit: %.2f\n", buy_index, sell_index, max_profit);
    } else {
        printf("No profitable trade found.\n");
    }
}

int main() {
    double prices[] = {100.0, 180.0, 260.0, 310.0, 40.0, 535.0, 695.0};
    int length = sizeof(prices) / sizeof(prices[0]);
    optimize_paper_strategy(prices, length);
    return 0;
}
