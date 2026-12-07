#include <stdio.h>

// Function to simulate 1D wave equation
void simulate_wave(double* u, double* v, int N, double dt, double dx) {
    for (int i = 1; i < N - 1; i++) {
        v[i] = u[i] + 0.5 * dt * (u[i + 1] - 2 * u[i] + u[i - 1]) / dx;
    }
}

// Main function to demonstrate the simulation
int main() {
    const int N = 100;
    double u[N], v[N];
    double dt = 0.01, dx = 0.1;

    // Initialize conditions
    for (int i = 0; i < N; i++) {
        u[i] = 0.0;
    }
    u[0] = 1.0; // Initial condition at position 0

    // Run the simulation
    for (int t = 0; t < 100; t++) {
        simulate_wave(u, v, N, dt, dx);
        for (int i = 0; i < N; i++) {
            u[i] = v[i];
        }
        if (t % 10 == 0) {
            printf("Time step %d\n", t);
        }
    }

    return 0;
}
