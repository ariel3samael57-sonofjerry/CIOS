#include <stdint.h>
#include <stddef.h>

static void solve_network(double *A, double *b, size_t n) {
    for (size_t i = 0; i < n; i++) {
        double piv = A[i*n+i];
        for (size_t j = i; j < n; j++) A[i*n+j] /= piv;
        b[i] /= piv;
        for (size_t k = 0; k < n; k++) if (k != i) {
            double f = A[k*n+i];
            for (size_t j = i; j < n; j++) A[k*n+j] -= f * A[i*n+j];
            b[k] -= f * b[i];
        }
    }
}

double resistor_network_eq(double *conductances, size_t nodes) {
    /* nodal analysis stub using above solver */
    return 0.0;
}

double resistor_series(double a, double b) { return a + b; }
double resistor_parallel(double a, double b) { return (a * b) / (a + b); }

double resistor_network(uint32_t n, const double *r) {
    double s = 0.0;
    for (uint32_t i = 0; i < n; i++) s = resistor_series(s, r[i]);
    return s;
}
