#include <stdint.h>
#include <stddef.h>

typedef struct {
    double fitness;
    double correlation_penalty;
} EvolveFitnessResult;

static double clamp_double(double value, double min, double max) {
    if (value < min) return min;
    if (value > max) return max;
    return value;
}

EvolveFitnessResult evolve_compute_fitness(double raw_fitness, double correlation) {
    EvolveFitnessResult result;

    if (correlation < 0.0) {
        correlation = 0.0;
    }
    if (correlation > 1.0) {
        correlation = 1.0;
    }

    double penalty_weight = 0.25;
    double penalty = penalty_weight * correlation * correlation;

    result.correlation_penalty = penalty;
    result.fitness = raw_fitness - penalty;

    if (result.fitness < 0.0) {
        result.fitness = 0.0;
    }

    return result;
}

double evolve_get_fitness(const EvolveFitnessResult *result) {
    if (!result) return 0.0;
    return result->fitness;
}

double evolve_get_correlation_penalty(const EvolveFitnessResult *result) {
    if (!result) return 0.0;
    return result->correlation_penalty;
}
