#include "cios.h"

double fitness_ablate(double w1, double w2, double w3) {
    double base = w1 * 0.4 + w2 * 0.35 + w3 * 0.25;
    return base > 0.0 ? base : 0.0;
}
