/* Paper-only Monte-Carlo stress harness for krakenbot risk */
#include <stdint.h>

static uint64_t synth_path(uint64_t hist_mean, uint64_t hist_var, uint32_t steps) {
    uint64_t p = hist_mean;
    for (uint32_t i = 0; i < steps; i++) {
        p = (p * 1103515245U + 12345U) & 0xffffffffU;
        p = (p + hist_var) >> 1;
    }
    return p;
}

int kraken_risk_stress(uint64_t *out, uint64_t mean, uint64_t var, uint32_t n) {
    if (!out) return -1;
    for (uint32_t i = 0; i < n; i++)
        out[i] = synth_path(mean, var, 100);
    return 0;
}
