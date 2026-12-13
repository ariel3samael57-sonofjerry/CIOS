#include "linalg.h"
#include "units.h"

double solve_resistor_network(double* r, int n) {
    matrix_t m = linalg_build(n);
    units_convert(r, n, OHM);
    double v = linalg_solve(&m, r, n);
    linalg_free(&m);
    return v;
}
