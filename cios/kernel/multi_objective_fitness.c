#include <stdio.h>

// Define the weights for each objective
#define WEIGHT_KRAKEN 0.4
#define WEIGHT_GEMINI 0.3
#define WEIGHT_GROQ 0.2
#define WEIGHT_LOCAL 0.1

// Function to calculate the weighted fitness
double calculate_weighted_fitness(double kraken, double gemini, double groq, double local) {
    return (kraken * WEIGHT_KRAKEN) +
           (gemini * WEIGHT_GEMINI) +
           (groq * WEIGHT_GROQ) +
           (local * WEIGHT_LOCAL);
}

int main() {
    // Example fitness values
    double kraken_fitness = 0.9;
    double gemini_fitness = 0.8;
    double groq_fitness = 0.7;
    double local_fitness = 0.6;

    // Calculate the total weighted fitness
    double total_fitness = calculate_weighted_fitness(kraken_fitness, gemini_fitness, groq_fitness, local_fitness);

    // Print the result
    printf("Total Weighted Fitness: %f\n", total_fitness);

    return 0;
}
