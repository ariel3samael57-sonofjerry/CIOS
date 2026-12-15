#include <stdint.h>

double dot_product_units(double *a, double *b, int n, double unit_a, double unit_b) {
    double sum = 0.0;
    for (int i = 0; i < n; i++) {
        sum += a[i] * b[i];
    }
    return sum * unit_a * unit_b;
}
