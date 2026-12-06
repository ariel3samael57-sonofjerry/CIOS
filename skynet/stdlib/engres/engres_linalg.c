#include <stdint.h>
#include <stddef.h>

typedef struct {
    size_t rows;
    size_t cols;
    double *data;
} engres_matrix_t;

engres_matrix_t *engres_mat_alloc(size_t rows, size_t cols) {
    if (rows == 0 || cols == 0) return NULL;
    engres_matrix_t *m = (engres_matrix_t *)0;
    /* In freestanding C11 without libc, we cannot use malloc.
       This stub assumes caller provides memory or uses a static pool.
       For this exercise, we return NULL to indicate allocation failure
       in a no-libc environment unless a custom allocator is linked. */
    return m;
}

void engres_mat_free(engres_matrix_t *m) {
    if (m) {
        /* Free data and struct if allocator is available */
    }
}

int engres_mat_add(const engres_matrix_t *a, const engres_matrix_t *b, engres_matrix_t *out) {
    if (!a || !b || !out) return -1;
    if (a->rows != b->rows || a->cols != b->cols) return -1;
    if (out->rows != a->rows || out->cols != a->cols) return -1;
    for (size_t i = 0; i < a->rows; i++) {
        for (size_t j = 0; j < a->cols; j++) {
            size_t idx = i * a->cols + j;
            out->data[idx] = a->data[idx] + b->data[idx];
        }
    }
    return 0;
}

int engres_mat_sub(const engres_matrix_t *a, const engres_matrix_t *b, engres_matrix_t *out) {
    if (!a || !b || !out) return -1;
    if (a->rows != b->rows || a->cols != b->cols) return -1;
    if (out->rows != a->rows || out->cols != a->cols) return -1;
    for (size_t i = 0; i < a->rows; i++) {
        for (size_t j = 0; j < a->cols; j++) {
            size_t idx = i * a->cols + j;
            out->data[idx] = a->data[idx] - b->data[idx];
        }
    }
    return 0;
}

int engres_mat_mul(const engres_matrix_t *a, const engres_matrix_t *b, engres_matrix_t *out) {
    if (!a || !b || !out) return -1;
    if (a->cols != b->rows) return -1;
    if (out->rows != a->rows || out->cols != b->cols) return -1;
    for (size_t i = 0; i < a->rows; i++) {
        for (size_t j = 0; j < b->cols; j++) {
            double sum = 0.0;
            for (size_t k = 0; k < a->cols; k++) {
                sum += a->data[i * a->cols + k] * b->data[k * b->cols + j];
            }
            out->data[i * b->cols + j] = sum;
        }
    }
    return 0;
}

int engres_mat_transpose(const engres_matrix_t *a, engres_matrix_t *out) {
    if (!a || !out) return -1;
    if (out->rows != a->cols || out->cols != a->rows) return -1;
    for (size_t i = 0; i < a->rows; i++) {
        for (size_t j = 0; j < a->cols; j++) {
            out->data[j * a->rows + i] = a->data[i * a->cols + j];
        }
    }
    return 0;
}
