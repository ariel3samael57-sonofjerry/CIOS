#include <stdint.h>

typedef struct {
    uint8_t adx;
    uint8_t threshold;
} adx_gate_t;

int adx_gate_pass(const adx_gate_t *g) {
    if (g == 0) return 0;
    return g->adx >= g->threshold;
}

int paper_regime_detect(const adx_gate_t *g, uint8_t trend_strength) {
    if (g == 0) return 0;
    if (!adx_gate_pass(g)) return 0;
    return trend_strength > 0;
}

int test_adx_gate(void) {
    adx_gate_t g = { .adx = 25, .threshold = 20 };
    if (adx_gate_pass(&g) != 1) return 1;
    if (paper_regime_detect(&g, 1) != 1) return 1;

    adx_gate_t g2 = { .adx = 15, .threshold = 20 };
    if (adx_gate_pass(&g2) != 0) return 1;
    if (paper_regime_detect(&g2, 1) != 0) return 1;

    if (adx_gate_pass(0) != 0) return 1;
    if (paper_regime_detect(0, 1) != 0) return 1;

    return 0;
}

#ifdef CIOS_TEST
int main(void) {
    return test_adx_gate();
}
#endif
