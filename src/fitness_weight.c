#include <stdint.h>

double fitness_weight(double pf, double rf) {
    if (pf <= 0.0 || rf <= 0.0) return 0.0;
    return 0.7 * pf + 0.3 * rf;
}
