#include <stdio.h>

// Function to calculate the fitness of a portfolio
double calculate_fitness(double *returns, int n) {
    double sum = 0.0;
    for (int i = 0; i < n; i++) {
        sum += returns[i];
    }
    return sum / n;
}

// Function to calculate the drawdown penalty term
double calculate_drawdown_penalty(double *returns, int n) {
    double max_return = returns[0];
    double drawdown = 0.0;
    for (int i = 1; i < n; i++) {
        if (returns[i] > max_return) {
            max_return = returns[i];
        } else {
            drawdown += max_return - returns[i];
        }
    }
    return drawdown / max_return;
}

// Multi-objective fitness function incorporating drawdown penalty
double multi_objective_fitness(double *returns, int n) {
    double fitness = calculate_fitness(returns, n);
    double drawdown_penalty = calculate_drawdown_penalty(returns, n);
    return fitness - drawdown_penalty;
}
