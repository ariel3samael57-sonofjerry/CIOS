#include <stdint.h>

double resistor_series(double a, double b) { return a + b; }
double resistor_parallel(double a, double b) { return (a * b) / (a + b); }

double resistor_network(uint32_t n, const double *r) {
    double s = 0.0;
    for (uint32_t i = 0; i < n; i++) s = resistor_series(s, r[i]);
    return s;
}
