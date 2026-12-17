#include "linalg.h"
double solve_resistor_network(double* G, double* I, int n) {
    return linalg_solve(G, I, n);
}
