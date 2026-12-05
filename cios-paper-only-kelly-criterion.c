/*
 * Paper-only Kelly-criterion sizing for simulated trades.
 * This code is for testing purposes only and should not be used in production.
 */

#include <stdio.h>
#include <stdlib.h>
#include <math.h>

// Function to calculate the Kelly criterion for a given trade
double kelly_criterion(double win_prob, double odds, double risk_free_rate) {
    return (win_prob * odds - (1 - win_prob)) / (odds - risk_free_rate);
}

// Function to simulate a trade using Kelly criterion
void simulate_trade(double win_prob, double odds, double risk_free_rate, double initial_capital) {
    double bet_size = kelly_criterion(win_prob, odds, risk_free_rate) * initial_capital;
    if (bet_size > initial_capital) {
        bet_size = initial_capital;
    }

    // Simulate the trade outcome
    double result = rand() % 2 == 0 ? win_prob : 1 - win_prob;
    double final_capital = initial_capital + bet_size * (result * odds - 1);

    printf("Initial Capital: %.2f\n", initial_capital);
    printf("Bet Size: %.2f\n", bet_size);
    printf("Result: %.2f\n", result);
    printf("Final Capital: %.2f\n", final_capital);
}

int main() {
    srand(time(NULL));

    double win_prob = 0.6; // Probability of winning
    double odds = 2.0;     // Odds offered by the bookmaker
    double risk_free_rate = 0.01; // Risk-free rate (e.g., short-term interest rate)
    double initial_capital = 1000.0; // Initial capital

    simulate_trade(win_prob, odds, risk_free_rate, initial_capital);

    return 0;
}
