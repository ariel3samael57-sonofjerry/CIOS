/*
 * Copyright (c) 2023 Your Company Name. All rights reserved.
 *
 * This software is provided 'as-is', without any express or implied warranty.
 * In no event will the authors be held liable for any damages arising from the use of this software.
 */

#include <stdio.h>
#include <stdlib.h>
#include <time.h>

// Function to perform Monte Carlo simulation
void monte_carlo_simulation(int iterations) {
    srand(time(NULL));
    int success_count = 0;

    for (int i = 0; i < iterations; i++) {
        // Simulate some random process
        double result = ((double)rand() / RAND_MAX);
        if (result > 0.5) {
            success_count++;
        }
    }

    printf("Monte Carlo Simulation Results:\n");
    printf("Iterations: %d\n", iterations);
    printf("Success Rate: %.2f%%\n", ((double)success_count / iterations) * 100);
}

// Main function to run the Monte Carlo test
int main(int argc, char *argv[]) {
    if (argc != 2) {
        fprintf(stderr, "Usage: %s <number_of_iterations>\n", argv[0]);
        return 1;
    }

    int iterations = atoi(argv[1]);
    monte_carlo_simulation(iterations);

    return 0;
}
