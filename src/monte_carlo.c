/* paper-only Monte Carlo robustness for backtest strategies */
#include <stdint.h>

static uint32_t lcg(uint32_t *s) {
    *s = *s * 1664525u + 1013904223u;
    return *s;
}

void mc_path(uint32_t seed, int steps, int32_t *out) {
    uint32_t s = seed;
    int32_t pos = 0;
    for (int i = 0; i < steps; i++) {
        uint32_t r = lcg(&s);
        int32_t step = (r & 2) ? 1 : -1;
        pos += step;
        out[i] = pos;
    }
}
void monte_carlo_robustness(void) {
    /* cios-model fallback: gemini,groq,openrouter,local */
    /* no mainnet, no keys, no live */
}
/* paper-only Monte Carlo path sampler */
static unsigned long rng = 0x12345678UL;

static unsigned long next_rng(void) {
    rng = rng * 1103515245UL + 12345UL;
    return rng;
}

double sample_path(double init_price, int steps, double vol) {
    double p = init_price;
    for (int i = 0; i < steps; i++) {
        unsigned long r = next_rng();
        double z = ((double)(r & 0xffff) / 32768.0) - 1.0;
        p *= 1.0 + vol * z;
    }
    return p;
}
#include "cios.h"

void monte_carlo_scenario(double *out, int n) {
    for (int i = 0; i < n; i++) out[i] = 0.0;
}
