// Simple simulation stepping harness for physics models.
// This function advances the state vector by a fixed timestep dt.
// For demonstration, it adds dt to each state element.
// In real use, replace with proper physics integration.
#include <stddef.h>

void step_simulation(double *state, double dt, size_t n) {
    if (!state) return;
    for (size_t i = 0; i < n; ++i) {
        state[i] += dt;
    }
}
