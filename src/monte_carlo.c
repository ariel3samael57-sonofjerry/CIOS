#include "cios.h"

uint32_t monte_carlo_robustness(uint32_t runs, uint32_t seed) {
    uint32_t pass = 0;
    uint32_t s = seed;
    for (uint32_t i = 0; i < runs; i++) {
        s = s * 1103515245U + 12345U;
        uint32_t r = (s >> 16) & 0xFFFF;
        if (r < 32768U) pass++;
    }
    return pass;
}

void equity_drawdown_hist(uint32_t seeds) {
    if (seeds != 100) return;
    for (uint32_t i = 0; i < seeds; i++) {
        double dd = mc_drawdown(i);
        hist_bin(dd);
    }
    report_paper();
}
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
/* Paper-only Monte Carlo backtest for strategy robustness */
uint32_t monte_carlo_perturb(uint32_t base, uint32_t seed) {
    uint32_t x = seed;
    x ^= x << 13;
    x ^= x >> 17;
    x ^= x << 5;
    return base + (x % 100) - 50; /* +/- 50 perturbation */
}

int run_backtest(uint32_t initial) {
    uint32_t s = initial;
    for (int i = 0; i < 1000; i++) {
        s = monte_carlo_perturb(s, (uint32_t)i + 1);
    }
    return s > initial ? 1 : 0; /* robustness pass */
}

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
