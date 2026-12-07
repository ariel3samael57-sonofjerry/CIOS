#include <stdio.h>
#include <stdlib.h>
#include <time.h>

// Function to simulate paper trade
void simulate_paper_trade(double initial_balance, double *prices) {
    double balance = initial_balance;
    int n_prices = sizeof(prices) / sizeof(prices[0]);

    for (int i = 1; i < n_prices; i++) {
        if (prices[i] > prices[i - 1]) {
            balance += (balance * 0.01); // Buy at a slight discount
        } else if (prices[i] < prices[i - 1]) {
            balance -= (balance * 0.01); // Sell at a slight premium
        }
    }

    printf("Final Balance: %.2f\n", balance);
}

int main() {
    srand(time(NULL));
    double prices[] = {100.0, 102.0, 98.0, 101.0, 103.0};
    double initial_balance = 1000.0;

    simulate_paper_trade(initial_balance, prices);

    return 0;
}
