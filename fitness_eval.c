#include <stdio.h>
#include <math.h>

// Function to calculate the maximum adverse excursion
double max_adverse_excursion(double *values, int count) {
    double max_excursion = 0.0;
    double current_min = values[0];
    for (int i = 1; i < count; i++) {
        if (values[i] < current_min) {
            max_excursion = fmax(max_excursion, current_min - values[i]);
            current_min = values[i];
        }
    }
    return max_excursion;
}

// Extend fitness evaluation with maximum adverse excursion penalty
double extend_fitness(double *values, int count) {
    double max_excursion = max_adverse_excursion(values, count);
    double fitness = 0.0; // Placeholder for existing fitness calculation
    // Assuming fitness calculation is sum of values for simplicity
    for (int i = 0; i < count; i++) {
        fitness += values[i];
    }
    // Apply penalty for maximum adverse excursion
    fitness -= max_excursion * 0.1; // Penalty factor of 0.1
    return fitness;
}
