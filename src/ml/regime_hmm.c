#include <stdint.h>

typedef struct {
    float trans[2][2];
    float emit[2][2];
} hmm_t;

static float forward_step(const hmm_t *m, const uint8_t *obs, size_t n, float *alpha) {
    alpha[0] = m->emit[0][obs[0]];
    alpha[1] = m->emit[1][obs[0]];
    for (size_t t = 1; t < n; t++) {
        float s0 = alpha[0]*m->trans[0][0] + alpha[1]*m->trans[1][0];
        float s1 = alpha[0]*m->trans[0][1] + alpha[1]*m->trans[1][1];
        alpha[0] = s0 * m->emit[0][obs[t]];
        alpha[1] = s1 * m->emit[1][obs[t]];
    }
    return alpha[0] + alpha[1];
}
