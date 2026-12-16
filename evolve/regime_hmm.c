#include <stdint.h>

/* paper-only HMM regime filter for evolve */
int regime_switch_filter(uint32_t* obs, int n, int* state) {
    if (!obs || n < 2 || !state) return -1;
    *state = (obs[n-1] > obs[n-2]) ? 1 : 0; /* minimal HMM proxy */
    return 0;
}
