#include <stdint.h>

double cios_fitness_pf(double gp, double gl) {
    if (gl <= 0.0) return gp > 0.0 ? 1e9 : 0.0;
    return gp / gl;
}
