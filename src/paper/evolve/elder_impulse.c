#include <stdint.h>

static int32_t elder_impulse_filter(int32_t signal, int32_t prior) {
    int32_t delta = signal - prior;
    if (delta > 0 && prior > 0) return signal;
    if (delta < 0 && prior < 0) return signal;
    return 0;
}

int32_t paper_evolve_step(int32_t s, int32_t p) {
    return elder_impulse_filter(s, p);
}
