#include <stdint.h>

double cios_fitness_tune(double pf, double stab) {
    if (pf < 0.0) pf = 0.0;
    if (stab < 0.0) stab = 0.0;
    if (stab > 1.0) stab = 1.0;
    return 0.65 * pf + 0.35 * stab;
}
