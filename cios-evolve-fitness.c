#include <stdio.h>
#include <stdlib.h>

#define MAX_DRAWDOWN_THRESHOLD 0.10

typedef struct {
    double balance;
    double highest_balance;
} Portfolio;

double calculate_drawdown(Portfolio *portfolio) {
    return (portfolio->balance - portfolio->highest_balance) / portfolio->highest_balance;
}

void penalize_exceeding_max_drawdown(Portfolio *portfolio) {
    if (calculate_drawdown(portfolio) > MAX_DRAWDOWN_THRESHOLD) {
        printf("Drawdown exceeds max threshold of %.2f%%\n", MAX_DRAWDOWN_THRESHOLD * 100);
        // Implement penalty logic here
    }
}

int main() {
    Portfolio portfolio = {1000.0, 1000.0};
    portfolio.balance = 950.0;
    penalize_exceeding_max_drawdown(&portfolio);
    return 0;
}
#include <stdio.h>

// Function to calculate maximum drawdown
double max_drawdown(double *prices, int n) {
    double max_price = prices[0];
    double min_price = prices[0];
    double max_drawdown = 0;

    for (int i = 1; i < n; i++) {
        if (prices[i] > max_price) {
            max_price = prices[i];
        } else {
            double current_drawdown = (max_price - prices[i]) / max_price;
            if (current_drawdown > max_drawdown) {
                max_drawdown = current_drawdown;
            }
        }
        if (prices[i] < min_price) {
            min_price = prices[i];
        }
    }

    return max_drawdown;
}

// Function to update fitness with maximum drawdown penalty
void update_fitness_with_max_drawdown(double *fitness, double *prices, int n, double penalty_factor) {
    double max_dd = max_drawdown(prices, n);
    fitness[0] -= penalty_factor * max_dd;
}
