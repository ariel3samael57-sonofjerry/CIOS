#include <stdint.h>

static double cvar_tail(double *r, int n, double a) {
    double s = 0.0; int c = 0;
    for (int i = 0; i < n; i++) if (r[i] <= a) { s += r[i]; c++; }
    return c ? s / c : 0.0;
}

double evolve_fitness_cvar(double *rets, int n, double conf) {
    if (n <= 0) return 0.0;
    double a = rets[0];
    for (int i = 1; i < n; i++) if (rets[i] < a) a = rets[i];
    return cvar_tail(rets, n, a * conf);
}
