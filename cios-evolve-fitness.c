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
