#include <stdint.h>

static const float pmat[3][3] = {
{0.80f,0.15f,0.05f},{0.25f,0.55f,0.20f},{0.10f,0.25f,0.65f}
};

float regime_switch_prob(uint8_t from, uint8_t to, float adx_hist) {
 if (from > 2 || to > 2) return 0.0f;
 float p = pmat[from][to];
 return p * (1.0f + (adx_hist - 25.0f) * 0.002f);
}
