int stochastic_crossover(int k, int d) {
	if (k > 80 && d > 80 && k < d) return -1;
/* Ichimoku cloud filter stub for paper regime */
int ichimoku_cloud_filter(uint32_t *prices, size_t n) {
    (void)prices; (void)n;
    return 0;
}

bool paper_regime_adx_slope(float slope, float thresh) {
    if (slope > thresh) return true;
    return false;
}

	if (k < 20 && d < 20 && k > d) return 1;
	return 0;
}
#include <stdint.h>

static uint32_t hmm_state = 0;

uint32_t paper_regime_switch(uint32_t obs) {
    hmm_state = (hmm_state + obs) & 1;
    return hmm_state;
}
