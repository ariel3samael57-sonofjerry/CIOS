#include "paper_evolve.h"

static float rp_weights[4] = {0.25f, 0.25f, 0.25f, 0.25f};

void configure_risk_parity(float w0, float w1, float w2, float w3) {
    rp_weights[0] = w0; rp_weights[1] = w1;
    rp_weights[2] = w2; rp_weights[3] = w3;
}

float apply_risk_parity(int idx, float fitness) {
    if (idx < 0 || idx > 3) return fitness;
    return fitness * rp_weights[idx];
}
