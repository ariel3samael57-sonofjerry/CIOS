#include <stdio.h>
#include <stdlib.h>

// Function to simulate transaction costs and slippage
double calculate_transaction_costs(double amount, double price, double fee_rate) {
    return amount * price * fee_rate;
}

// Function to simulate slippage
double simulate_slippage(double amount, double price, double slippage_rate) {
    return amount * price * (1 + slippage_rate);
}

// Main function to perform cost-aware backtesting
void cost_aware_backtesting(double initial_amount, double buy_price, double sell_price, double fee_rate, double slippage_rate) {
    // Calculate buy cost
    double buy_cost = calculate_transaction_costs(initial_amount, buy_price, fee_rate);
    double adjusted_buy_price = simulate_slippage(initial_amount, buy_price, slippage_rate);
    printf("Buy Cost: %.2f\n", buy_cost);
    printf("Adjusted Buy Price: %.2f\n", adjusted_buy_price);

    // Calculate sell cost
    double sell_amount = initial_amount;
    double sell_value = sell_amount * sell_price;
    double sell_cost = calculate_transaction_costs(sell_amount, sell_price, fee_rate);
    double adjusted_sell_price = simulate_slippage(sell_amount, sell_price, slippage_rate);
    printf("Sell Value: %.2f\n", sell_value);
    printf("Sell Cost: %.2f\n", sell_cost);
    printf("Adjusted Sell Price: %.2f\n", adjusted_sell_price);

    // Calculate net profit
    double net_profit = sell_value - buy_cost - sell_cost;
    printf("Net Profit: %.2f\n", net_profit);
}

int main() {
    double initial_amount = 1000.0;
    double buy_price = 3000.0;
    double sell_price = 3500.0;
    double fee_rate = 0.001;
    double slippage_rate = 0.002;

    cost_aware_backtesting(initial_amount, buy_price, sell_price, fee_rate, slippage_rate);

    return 0;
}
