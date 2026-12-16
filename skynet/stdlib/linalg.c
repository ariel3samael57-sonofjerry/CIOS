#include <stddef.h>

double skynet_linalg_matrix_norm_frobenius(const double *m, int rows, int cols) {
    double s = 0.0;
    for (int i = 0; i < rows * cols; i++) s += m[i] * m[i];
    return sqrt(s);
}

void mat_mul(double *c, const double *a, const double *b, size_t n) {
  for (size_t i = 0; i < n; i++)
    for (size_t j = 0; j < n; j++) {
      c[i * n + j] = 0;
      for (size_t k = 0; k < n; k++)
        c[i * n + j] += a[i * n + k] * b[k * n + j];
    }
}
#include <stdbool.h>

bool skynet_linalg_solve2(double a, double b, double c, double d, double y1, double y2, double *x1, double *x2) {
    double det = a*d - b*c;
    if (det == 0.0) return false;
    *x1 = (d*y1 - b*y2) / det;
    *x2 = (a*y2 - c*y1) / det;
    return true;
}
#include <stddef.h>

void skynet_vec3_cross(double r[3], const double a[3], const double b[3]) {
    r[0] = a[1] * b[2] - a[2] * b[1];
    r[1] = a[2] * b[0] - a[0] * b[2];
    r[2] = a[0] * b[1] - a[1] * b[0];
}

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
