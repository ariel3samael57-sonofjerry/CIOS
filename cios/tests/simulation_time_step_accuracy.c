#include <stdio.h>
#include <stdlib.h>
#include <time.h>

// Function to simulate time step accuracy
void simulate_time_step(double expected_step) {
    clock_t start = clock();
    double elapsed;

    // Simulate some work
    while ((elapsed = (double)(clock() - start) / CLOCKS_PER_SEC) < expected_step);

    printf("Expected step: %f seconds\n", expected_step);
    printf("Elapsed time: %f seconds\n", elapsed);
}

int main() {
    // Test cases
    simulate_time_step(1.0);  // Should take approximately 1 second
    simulate_time_step(0.5);  // Should take approximately 0.5 seconds
    simulate_time_step(2.0);  // Should take approximately 2 seconds

    return 0;
}

// Note: This test should fail if the system clock resolution is too low or if the simulated work is too fast/slow.
// To ensure accuracy, consider using a higher-resolution timer or a more complex workload.
