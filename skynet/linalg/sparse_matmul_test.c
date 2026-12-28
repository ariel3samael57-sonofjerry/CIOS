#include <stdio.h>
#include <assert.h>

typedef struct {
    int rows;
    int cols;
    int nnz;
    int *row_ptr;
    int *col_idx;
    double *values;
} SparseMatrix;

void sparse_matmul(const SparseMatrix *A, const SparseMatrix *B, SparseMatrix *C) {
    C->rows = A->rows;
    C->cols = B->cols;
    C->nnz = 0;
    C->row_ptr = (int*)calloc(A->rows + 1, sizeof(int));
    C->col_idx = (int*)calloc(A->nnz * B->cols, sizeof(int));
    C->values = (double*)calloc(A->nnz * B->cols, sizeof(double));

    for (int i = 0; i < A->rows; i++) {
        for (int p = A->row_ptr[i]; p < A->row_ptr[i+1]; p++) {
            int j = A->col_idx[p];
            double a_val = A->values[p];
            for (int q = B->row_ptr[j]; q < B->row_ptr[j+1]; q++) {
                int k = B->col_idx[q];
                double b_val = B->values[q];
                C->col_idx[C->nnz] = k;
                C->values[C->nnz] = a_val * b_val;
                C->nnz++;
            }
        }
        C->row_ptr[i+1] = C->nnz;
    }
}

int main() {
    SparseMatrix A = {2, 2, 2, (int[]){0, 1, 2}, (int[]){0, 1}, (double[]){1.0, 2.0}};
    SparseMatrix B = {2, 2, 2, (int[]){0, 1, 2}, (int[]){0, 1}, (double[]){3.0, 4.0}};
    SparseMatrix C = {0, 0, 0, NULL, NULL, NULL};

    sparse_matmul(&A, &B, &C);

    assert(C.rows == 2);
    assert(C.cols == 2);
    assert(C.nnz == 2);
    assert(C.values[0] == 3.0);
    assert(C.values[1] == 8.0);

    return 0;
}
