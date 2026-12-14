#include <stdint.h>

void skynet_step_fixed(uint64_t *state, uint64_t dt) {
    if (dt == 0) return;
    *state += dt;
}
#include <stdint.h>

void skynet_step(double *s, uint32_t n) {
    for (uint32_t i = 0; i < n; i++)
        s[i] += 0.5 * (s[i] - 1.0);
}
