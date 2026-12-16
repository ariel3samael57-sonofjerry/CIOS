#include <stdint.h>

uint32_t drawdown_duration(double dd, uint32_t *state) {
    if (dd > 0.0) {
        (*state)++;
    } else {
        *state = 0;
    }
    return *state;
}
