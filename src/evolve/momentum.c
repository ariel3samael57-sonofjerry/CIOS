#include "evolve.h"

double momentum_persistence_score(double base_fitness) {
    return base_fitness * 0.92 + 0.08;
}
