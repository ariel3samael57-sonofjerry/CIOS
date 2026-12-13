#include <stdint.h>

void eda_simulation_step(int32_t *state, int32_t *delta, size_t n) {
    for (size_t i = 0; i < n; i++) {
        state[i] += delta[i];
    }
}
