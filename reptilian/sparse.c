#include <stdint.h>
#include <stddef.h>

typedef struct {
    int64_t nnz;
    int64_t rows;
    int64_t cols;
    int64_t *row_idx;
    int64_t *col_idx;
    double *values;
} coo_matrix_t;

void coo_matvec(const coo_matrix_t *A, const double *x, double *y) {
    if (!A || !x || !y) return;

    for (int64_t i = 0; i < A->rows; i++) {
        y[i] = 0.0;
    }

    for (int64_t k = 0; k < A->nnz; k++) {
        int64_t r = A->row_idx[k];
        int64_t c = A->col_idx[k];
        double v = A->values[k];

        if (r >= 0 && r < A->rows && c >= 0 && c < A->cols) {
            y[r] += v * x[c];
        }
    }
}

void coo_free(coo_matrix_t *A) {
    if (!A) return;
    free(A->row_idx);
    free(A->col_idx);
    free(A->values);
    free(A);
}

coo_matrix_t *coo_create(int64_t rows, int64_t cols, int64_t nnz) {
    coo_matrix_t *A = malloc(sizeof(coo_matrix_t));
    if (!A) return NULL;
    A->rows = rows;
    A->cols = cols;
    A->nnz = nnz;
    A->row_idx = malloc(nnz * sizeof(int64_t));
    A->col_idx = malloc(nnz * sizeof(int64_t));
    A->values = malloc(nnz * sizeof(double));
    return A;
}
