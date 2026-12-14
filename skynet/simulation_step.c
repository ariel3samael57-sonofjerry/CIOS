void simulation_step(unsigned *state) {
    for (unsigned i = 0; i < 4; i++) {
        *state = (*state * 1103515245U + 12345U) & 0x7fffffffU;
    }
}
#include <stdint.h>

/* paper/testnet stepping example for control research */
int32_t skynet_step(double *state, double input, double dt) {
    if (!state || dt <= 0.0) return -1;
    double deriv = input * 0.5;
    *state += deriv * dt;
    if (*state > 100.0) *state = 100.0;
    if (*state < -100.0) *state = -100.0;
    return 0;
}
