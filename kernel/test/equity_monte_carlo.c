#include <stdint.h>

static uint32_t lcg(uint32_t *s) { *s = *s * 1664525u + 1013904223u; return *s; }

int equity_curve_mc(double *curve, int steps, double init) {
    uint32_t s = 0x12345678u;
    curve[0] = init;
    for (int i = 1; i < steps; i++) {
        double r = ((lcg(&s) >> 8) & 0xffff) / 65536.0 - 0.5;
        curve[i] = curve[i-1] * (1.0 + r * 0.02);
    }
    return steps;
}
