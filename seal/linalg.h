#ifndef SEAL_LINALG_H
#define SEAL_LINALG_H

typedef struct { unsigned rows, cols; double *data; } seal_mat_t;

static inline void seal_transpose(seal_mat_t *dst, const seal_mat_t *src) {
    for (unsigned i = 0; i < src->rows; i++)
        for (unsigned j = 0; j < src->cols; j++)
            dst->data[j * dst->cols + i] = src->data[i * src->cols + j];
    dst->rows = src->cols; dst->cols = src->rows;
}

#endif /* SEAL_LINALG_H */
#ifndef SEAL_LINALG_H
#define SEAL_LINALG_H

#include <stddef.h>

/* Raw-array helpers. n <= 0 yields 0.0. */
double seal_dot(const double *a, const double *b, int n);
double seal_norm(const double *a, int n);

/* Sized vector / matrix types (heap-backed; free with seal_*_free). */
typedef struct {
    double *data;
    size_t len;
} seal_vec;

typedef struct {
    double *data;
    size_t rows;
    size_t cols;
} seal_mat;

/* Dot product of two sized vectors; mismatched or empty lengths yield 0.0. */
double seal_vec_dot(const seal_vec *a, const seal_vec *b);
/* Euclidean (L2) norm of a sized vector; NULL or empty yields 0.0. */
double seal_vec_norm(const seal_vec *v);

seal_vec seal_vec_new(size_t len);
seal_mat seal_mat_new(size_t rows, size_t cols);
void seal_vec_free(seal_vec *v);
void seal_mat_free(seal_mat *m);

#endif
