#include <stddef.h>

void vec3_cross(const double a[3], const double b[3], double out[3]) {
    out[0] = a[1]*b[2] - a[2]*b[1];
    out[1] = a[2]*b[0] - a[0]*b[2];
    out[2] = a[0]*b[1] - a[1]*b[0];
}

double vec_norm(const double *v, size_t n) {
    double s = 0.0;
    for (size_t i = 0; i < n; i++) {
        double x = v[i];
        s += x * x;
    }
    return s;
}
