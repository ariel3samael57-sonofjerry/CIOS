#include <stdbool.h>

bool skynet_linalg_solve2(double a, double b, double c, double d, double y1, double y2, double *x1, double *x2) {
    double det = a*d - b*c;
    if (det == 0.0) return false;
    *x1 = (d*y1 - b*y2) / det;
    *x2 = (a*y2 - c*y1) / det;
    return true;
}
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
