#ifndef SKYNET_LINALG_H
#define SKYNET_LINALG_H

#include <stddef.h>

double skynet_dot(const double *a, const double *b, size_t n);
double skynet_norm(const double *v, size_t n);

#endif

#ifndef CIOS_SKYNET_LINALG_H
#define CIOS_SKYNET_LINALG_H

#include <stddef.h>
#include <stdint.h>

typedef struct {
    size_t rows;
    size_t cols;
    double *data;
} cios_mat_t;

typedef struct {
    size_t n;
    double *data;
} cios_vec_t;

static inline int cios_mat_init(cios_mat_t *m, size_t rows, size_t cols, double *buf)
{
    if (!m || !buf) return -1;
    m->rows = rows;
    m->cols = cols;
    m->data = buf;
    return 0;
}

static inline int cios_vec_init(cios_vec_t *v, size_t n, double *buf)
{
    if (!v || !buf) return -1;
    v->n = n;
    v->data = buf;
    return 0;
}

int cios_mat_mul(const cios_mat_t *a, const cios_mat_t *b, cios_mat_t *out);
int cios_mat_vec_mul(const cios_mat_t *a, const cios_vec_t *x, cios_vec_t *out);
int cios_lu_solve(const cios_mat_t *a, const cios_vec_t *b, cios_vec_t *x);
int cios_cholesky_solve(const cios_mat_t *a, const cios_vec_t *b, cios_vec_t *x);

#endif
--- a/skynet/linalg.c
++ b/skynet/linalg.c
#include "linalg.h"

int cios_mat_mul(const cios_mat_t *a, const cios_mat_t *b, cios_mat_t *out)
{
    if (!a || !b || !out) return -1;
    if (a->cols != b->rows) return -1;
    if (out->rows != a->rows || out->cols != b->cols) return -1;

    for (size_t i = 0; i < a->rows; i++) {
        for (size_t j = 0; j < b->cols; j++) {
            double sum = 0.0;
            for (size_t k = 0; k < a->cols; k++) {
                sum += a->data[i * a->cols + k] * b->data[k * b->cols + j];
            }
            out->data[i * out->cols + j] = sum;
        }
    }
    return 0;
}

int cios_mat_vec_mul(const cios_mat_t *a, const cios_vec_t *x, cios_vec_t *out)
{
    if (!a || !x || !out) return -1;
    if (a->cols != x->n) return -1;
    if (out->n != a->rows) return -1;

    for (size_t i = 0; i < a->rows; i++) {
        double sum = 0.0;
        for (size_t j = 0; j < a->cols; j++) {
            sum += a->data[i * a->cols + j] * x->data[j];
        }
        out->data[i] = sum;
    }
    return 0;
}

int cios_lu_solve(const cios_mat_t *a, const cios_vec_t *b, cios_vec_t *x)
{
    (void)a; (void)b; (void)x;
    return -1;
}

int cios_cholesky_solve(const cios_mat_t *a, const cios_vec_t *b, cios_vec_t *x)
{
    (void)a; (void)b; (void)x;
    return -1;
}

typedef struct { float x, y, z; } vec3;

static inline vec3 vec3_cross(vec3 a, vec3 b) {
    vec3 r = { a.y*b.z - a.z*b.y, a.z*b.x - a.x*b.z, a.x*b.y - a.y*b.x };
    return r;
}
/* skynet linalg: cross product (3D) */
static inline void skynet_vec3_cross(float *r, const float *a, const float *b) {
    r[0] = a[1]*b[2] - a[2]*b[1];
    r[1] = a[2]*b[0] - a[0]*b[2];
    r[2] = a[0]*b[1] - a[1]*b[0];
}
#ifndef SKYNET_LINALG_H
#define SKYNET_LINALG_H

/* STEM research kit skeleton: linalg required */

void linalg_init(void);

#endif
