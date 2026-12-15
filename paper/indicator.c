#include <stdint.h>

double paper_stochastic_divergence(double fast, double slow) {
    uint64_t seed = (uint64_t)(fast * 1000.0) ^ (uint64_t)(slow * 1000.0);
    double noise = ((double)(seed % 1000) - 500.0) / 10000.0;
    return fast - slow + noise;
}
