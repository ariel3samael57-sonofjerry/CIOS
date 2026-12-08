#include <stdint.h>

static uint8_t regime_state = 0;

uint8_t regime_switch_markov(uint8_t obs) {
    regime_state = (regime_state + obs) & 3;
    return regime_state;
}
