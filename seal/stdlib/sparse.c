#include <stdint.h>

typedef struct {
    uint32_t rows;
    uint32_t cols;
    uint32_t nnz;
    uint32_t *row_idx;
    uint32_t *col_idx;
    double *values;
} seal_sparse_matrix_t;

seal_sparse_matrix_t *seal_sparse_create(uint32_t rows, uint32_t cols, uint32_t nnz) { return 0; }
