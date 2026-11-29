#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// Define the structure for a strategy
typedef struct {
    char name[256];
    double (*execute)(double, int);
} Strategy;

// Example strategy: Moving Average Crossover
double moving_average_crossover(double price, int period) {
    // Implementation of moving average crossover strategy
    return 0.0;
}

// Function to add a strategy to the portfolio
void add_strategy(Strategy *portfolio, int *count, Strategy strategy) {
    if (*count >= 10) { // Assuming a maximum of 10 strategies
        printf("Portfolio full!\n");
        return;
    }
    portfolio[*count] = strategy;
    (*count)++;
}

// Function to run the backtest
void run_backtest(Strategy *portfolio, int count, double prices[], int length) {
    for (int i = 0; i < length; i++) {
        for (int j = 0; j < count; j++) {
            printf("Running %s at price %.2f\n", portfolio[j].name, prices[i]);
            portfolio[j].execute(prices[i], i);
        }
    }
}

int main() {
    Strategy portfolio[10];
    int count = 0;

    // Add strategies to the portfolio
    Strategy ma_strategy = {"MA_Cross", moving_average_crossover};
    add_strategy(portfolio, &count, ma_strategy);

    // Sample price data
    double prices[] = {100.0, 102.0, 101.0, 103.0, 104.0};
    int length = sizeof(prices) / sizeof(prices[0]);

    // Run the backtest
    run_backtest(portfolio, count, prices, length);

    return 0;
}
