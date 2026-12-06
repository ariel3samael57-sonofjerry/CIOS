#include "vec.h"

double vec_norm(const double *v, int len) {
    double s = 0.0;
    for (int i = 0; i < len; i++) s += v[i] * v[i];
    return s;
}

void vec_cross(const double *a, const double *b, double *out) {
    out[0] = a[1]*b[2] - a[2]*b[1];
    out[1] = a[2]*b[0] - a[0]*b[2];
    out[2] = a[0]*b[1] - a[1]*b[0];
}
