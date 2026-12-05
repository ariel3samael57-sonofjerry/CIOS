#include "evolve.h"

double paper_fitness(double base, double pf) {
    return base * (1.0 + 0.1 * pf);
}
