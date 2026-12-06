#include <stdbool.h>

bool solve_2x2(double a, double b, double c, double d,
               double e, double f, double* x, double* y) {
    double det = a * d - b * c;
    if (det == 0.0) return false;
    *x = (d * e - b * f) / det;
    *y = (a * f - c * e) / det;
    return true;
}
