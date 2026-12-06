#include "seal/units.h"

double det(units_matrix_t m) {
    return m.data[0]*m.data[3] - m.data[1]*m.data[2];
}

units_matrix_t inv(units_matrix_t m) {
    double d = det(m);
    units_matrix_t r = {{m.data[3]/d, -m.data[1]/d, -m.data[2]/d, m.data[0]/d}};
    return r;
}
#include <math.h>

double seal_dot(const double *a, const double *b, int n) {
    double sum = 0.0;
    for (int i = 0; i < n; i++) {
        sum += a[i] * b[i];
    }
    return sum;
}

double seal_norm(const double *a, int n) {
    double sum = 0.0;
    for (int i = 0; i < n; i++) {
        sum += a[i] * a[i];
    }
    return sqrt(sum);
}
#include <stdint.h>
#include <stddef.h>

typedef struct {
    double *data;
    size_t len;
} seal_vec;

typedef struct {
    double *data;
    size_t rows;
    size_t cols;
} seal_mat;

double seal_dot(const seal_vec *a, const seal_vec *b) {
    if (!a || !b || a->len != b->len || a->len == 0) {
        return 0.0;
    }
    double sum = 0.0;
    for (size_t i = 0; i < a->len; i++) {
        sum += a->data[i] * b->data[i];
    }
    return sum;
}

seal_vec seal_vec_new(size_t len) {
    seal_vec v;
    v.len = len;
    v.data = (double*)0;
    if (len > 0) {
        extern void *malloc(size_t);
        v.data = (double*)malloc(len * sizeof(double));
    }
    return v;
}

seal_mat seal_mat_new(size_t rows, size_t cols) {
    seal_mat m;
    m.rows = rows;
    m.cols = cols;
    m.data = (double*)0;
    if (rows > 0 && cols > 0) {
        extern void *malloc(size_t);
        m.data = (double*)malloc(rows * cols * sizeof(double));
    }
    return m;
}
