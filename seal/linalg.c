void seal_linalg_matmul(const float *a, const float *b, float *c, int n) {
    for (int i = 0; i < n; i++) {
        for (int j = 0; j < n; j++) {
            float s = 0.0f;
            for (int k = 0; k < n; k++) s += a[i*n+k] * b[k*n+j];
            c[i*n+j] = s;
        }
    }
}
/* SEAL linear-algebra primitives (host C reference).
 * Job #2665: the old file defined seal_dot twice with two different
 * signatures and could not compile. The sized-vector dot is now
 * seal_vec_dot, and the types live in linalg.h. */
#include <math.h>
#include <stdlib.h>

#include "linalg.h"

double seal_dot(const double *a, const double *b, int n) {
    double sum = 0.0;
    if (!a || !b) return 0.0;
    for (int i = 0; i < n; i++) {
        sum += a[i] * b[i];
    }
    return sum;
}

double seal_norm(const double *a, int n) {
    double sum = 0.0;
    if (!a) return 0.0;
    for (int i = 0; i < n; i++) {
        sum += a[i] * a[i];
    }
    return sqrt(sum);
}

double seal_vec_dot(const seal_vec *a, const seal_vec *b) {
    if (!a || !b || !a->data || !b->data || a->len != b->len || a->len == 0) {
        return 0.0;
    }
    double sum = 0.0;
    for (size_t i = 0; i < a->len; i++) {
        sum += a->data[i] * b->data[i];
    }
    return sum;
}

double seal_vec_norm(const seal_vec *v) {
    if (!v || !v->data || v->len == 0) return 0.0;
    return sqrt(seal_vec_dot(v, v));
}

seal_vec seal_vec_new(size_t len) {
    seal_vec v;
    v.len = len;
    v.data = NULL;
    if (len > 0) {
        v.data = (double *)calloc(len, sizeof(double));
        if (!v.data) v.len = 0;
    }
    return v;
}

seal_mat seal_mat_new(size_t rows, size_t cols) {
    seal_mat m;
    m.rows = rows;
    m.cols = cols;
    m.data = NULL;
    if (rows > 0 && cols > 0 && rows <= ((size_t)-1) / cols) {
        m.data = (double *)calloc(rows * cols, sizeof(double));
    }
    if (!m.data) {
        m.rows = 0;
        m.cols = 0;
    }
    return m;
}

void seal_vec_free(seal_vec *v) {
    if (!v) return;
    free(v->data);
    v->data = NULL;
    v->len = 0;
}

void seal_mat_free(seal_mat *m) {
    if (!m) return;
    free(m->data);
    m->data = NULL;
    m->rows = 0;
    m->cols = 0;
}
