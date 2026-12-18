#include <stdint.h>
static uint32_t mc_equity(uint32_t seed, uint32_t steps) {
    uint32_t e = seed;
    for (uint32_t i = 0; i < steps; i++) {
        uint32_t r = (e * 1103515245U + 12345U) & 0x7fffffffU;
        e = (r & 1) ? e * 1009U / 1000U : e * 991U / 1000U;
    }
    return e;
}
void paper_monte_carlo_report(void) { mc_equity(10000, 1000); }
#include <stdint.h>

static double pivot_point(double high, double low, double close) {
    if (high <= 0 || low <= 0 || close <= 0) return 0.0;
    return (high + low + close) / 3.0;
}
