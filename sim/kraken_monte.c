#include <stdint.h>
static uint64_t rng = 0x123456789abcdef0ULL;
static inline uint64_t xorshift(void) { rng ^= rng << 13; rng ^= rng >> 7; rng ^= rng << 17; return rng; }
double equity_monte_carlo(double start, int steps, double vol) {
    double eq = start;
    for (int i = 0; i < steps; i++) {
        double r = ((double)(xorshift() & 0xffff) / 0xffff - 0.5) * vol;
        eq *= (1.0 + r);
        if (eq < 0.0) eq = 0.0;
    }
    return eq;
}
