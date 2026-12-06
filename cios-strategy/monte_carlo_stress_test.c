#include <stdio.h>
#include <stdlib.h>
#include <time.h>

// Function to simulate equity curve using Monte Carlo method
void monte_carlo_equity_curve(double initial_capital, double expected_return, double volatility, int days) {
    srand(time(NULL));
    double current_capital = initial_capital;
    for (int i = 0; i < days; i++) {
        double daily_return = expected_return + volatility * ((double)rand() / RAND_MAX);
        current_capital *= (1 + daily_return);
        printf("Day %d: Capital = %.2f\n", i + 1, current_capital);
    }
}

// Main function to run the Monte Carlo stress test
int main(int argc, char *argv[]) {
    if (argc != 5) {
        fprintf(stderr, "Usage: %s initial_capital expected_return volatility days\n", argv[0]);
        return 1;
    }

    double initial_capital = atof(argv[1]);
    double expected_return = atof(argv[2]);
    double volatility = atof(argv[3]);
    int days = atoi(argv[4]);

    monte_carlo_equity_curve(initial_capital, expected_return, volatility, days);

    return 0;
}
