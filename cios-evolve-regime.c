#include <stdio.h>
#include <stdlib.h>

// Define the fitness weights for different regimes
#define FITNESS_WEIGHT_PAPER 0.9
#define FITNESS_WEIGHT_TESTNET 0.8
#define FITNESS_WEIGHT_LOCAL 0.7

// Function to calculate the total fitness based on the current regime
double calculate_total_fitness(double paper_fitness, double testnet_fitness, double local_fitness) {
    return (paper_fitness * FITNESS_WEIGHT_PAPER +
            testnet_fitness * FITNESS_WEIGHT_TESTNET +
            local_fitness * FITNESS_WEIGHT_LOCAL);
}

int main() {
    // Example fitness values for demonstration purposes
    double paper_fitness = 0.95;
    double testnet_fitness = 0.85;
    double local_fitness = 0.75;

    // Calculate the total fitness
    double total_fitness = calculate_total_fitness(paper_fitness, testnet_fitness, local_fitness);

    // Print the total fitness
    printf("Total Fitness: %f\n", total_fitness);

    return 0;
}
