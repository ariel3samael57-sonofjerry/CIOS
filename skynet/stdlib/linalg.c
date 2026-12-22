#include <stddef.h>

double skynet_dot(const double *a, const double *b, size_t n) {
    double s = 0.0;
    for (size_t i = 0; i < n; i++) s += a[i] * b[i];
    return s;
}

/* test: assert(skynet_dot((double[]){1,2}, (double[]){3,4}, 2) == 11.0); */
#include <stddef.h>
#include <stdint.h>

typedef struct {
    size_t rows;
    size_t cols;
    double *data;
} matrix_t;

int matrix_transpose(const matrix_t *src, matrix_t *dst)
{
    if (!src || !dst || !src->data) {
        return -1;
    }

    dst->rows = src->cols;
    dst->cols = src->rows;

    if (src == dst) {
        double *tmp = (double *)__builtin_alloca(src->rows * src->cols * sizeof(double));
        if (!tmp) {
            return -1;
        }
        for (size_t i = 0; i < src->rows; i++) {
            for (size_t j = 0; j < src->cols; j++) {
                tmp[j * src->rows + i] = src->data[i * src->cols + j];
            }
        }
        for (size_t i = 0; i < src->rows * src->cols; i++) {
            dst->data[i] = tmp[i];
        }
        return 0;
    }

    if (!dst->data) {
        return -1;
    }

    for (size_t i = 0; i < src->rows; i++) {
        for (size_t j = 0; j < src->cols; j++) {
            dst->data[j * dst->cols + i] = src->data[i * src->cols + j];
        }
    }
    return 0;
}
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
