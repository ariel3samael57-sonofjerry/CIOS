// Fitness ablation utilities for multi-objective weighting.
// Used in paper evolve experiments.
// No external dependencies; works in freestanding environment.

// Compute weighted sum of objectives.
// objectives: array of objective values.
// weights: array of weighting coefficients (same length).
// n: number of objectives.
// Returns the weighted fitness.
static inline float weighted_fitness(const float *objectives, const float *weights, unsigned long n) {
    float sum = 0.0f;
    for (unsigned long i = 0; i < n; ++i) {
        sum += objectives[i] * weights[i];
    }
    return sum;
}

// Ablate (zero) a specific weight index to study its impact.
// weights: array of weighting coefficients (modified in place).
// n: number of weights.
// idx: index to zero; if out of range, no change.
static inline void ablate_weight(float *weights, unsigned long n, unsigned long idx) {
    if (idx < n) {
        weights[idx] = 0.0f;
    }
}

