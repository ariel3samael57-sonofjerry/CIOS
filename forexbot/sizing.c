#include <stdio.h>

// Function to calculate volatility-targeted sizing
double volatility_targeted_sizing(double account_balance, double volatility) {
    return account_balance * (volatility / 100);
}

// Function to calculate fixed 2 percent sizing
double fixed_two_percent_sizing(double account_balance) {
    return account_balance * 0.02;
}

int main() {
    double account_balance = 10000.0;
    double volatility = 1.5;

    double volatility_size = volatility_targeted_sizing(account_balance, volatility);
    double fixed_size = fixed_two_percent_sizing(account_balance);

    printf("Volatility Targeted Sizing: $%.2f\n", volatility_size);
    printf("Fixed 2 Percent Sizing: $%.2f\n", fixed_size);

    return 0;
}
