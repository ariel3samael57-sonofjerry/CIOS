/*
 * Monte Carlo Path Simulation for Paper Strategy Robustness
 */

#include <stdio.h>
#include <stdlib.h>
#include <time.h>

#define NUM_SIMULATIONS 1000
#define TIME_STEPS 252

double simulate_path(double initial_price, double volatility) {
    double price = initial_price;
    for (int i = 0; i < TIME_STEPS; i++) {
        double random_number = ((double)rand() / RAND_MAX);
        price *= exp((volatility * sqrt(1.0 / TIME_STEPS)) * (random_number - 0.5));
    }
    return price;
}

void monte_carlo_simulation(double initial_price, double volatility) {
    srand(time(NULL));
    double total_return = 0.0;
    for (int i = 0; i < NUM_SIMULATIONS; i++) {
        double final_price = simulate_path(initial_price, volatility);
        total_return += (final_price - initial_price) / initial_price;
    }
    double average_return = total_return / NUM_SIMULATIONS;
    printf("Average Return over %d simulations: %.2f%%\n", NUM_SIMULATIONS, average_return * 100);
}

int main() {
    double initial_price = 100.0;
    double volatility = 0.2;
    monte_carlo_simulation(initial_price, volatility);
    return 0;
}
