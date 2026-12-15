#include <stdint.h>

double volume_weighted_fitness(double fitness, double volume) {
    if (volume <= 0.0) return fitness;
    return fitness * volume;
}
