#include "fitness.h"

// Function to calculate tail-risk penalty term
static double calculate_tail_risk_penalty(double* returns, size_t count) {
    double max_return = -INFINITY;
    for (size_t i = 0; i < count; ++i) {
        if (returns[i] > max_return) {
            max_return = returns[i];
        }
    }
    return max_return * 0.1; // Example penalty factor
}

// Extended paper fitness function with tail-risk penalty
double extended_paper_fitness(double* returns, size_t count) {
    double base_fitness = calculate_base_fitness(returns, count);
    double tail_risk_penalty = calculate_tail_risk_penalty(returns, count);
    return base_fitness - tail_risk_penalty;
}
