#include "evolve.h"

static double weights[4] = {0.4, 0.3, 0.2, 0.1};

void tune_fitness_weights(double *objectives, int n) {
    if (n != 4) return;
    double sum = 0.0;
    for (int i = 0; i < 4; i++) {
        weights[i] = weights[i] * 0.9 + objectives[i] * 0.1;
        sum += weights[i];
    }
    for (int i = 0; i < 4; i++) weights[i] /= sum;
}

double apply_fitness_weights(double *objectives) {
    double score = 0.0;
    for (int i = 0; i < 4; i++) score += objectives[i] * weights[i];
    return score;
}
