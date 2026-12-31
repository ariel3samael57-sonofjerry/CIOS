#include <stdint.h>

typedef struct {
    uint32_t rows;
    uint32_t cols;
    const double *data;
} seal_matrix_t;

int seal_matrix_mul(
    const seal_matrix_t *a,
    const seal_matrix_t *b,
    double *out,
    uint32_t out_rows,
    uint32_t out_cols)
{
    if (!a || !b || !out) return -1;
    if (a->cols != b->rows) return -1;
    if (out_rows != a->rows || out_cols != b->cols) return -1;

    for (uint32_t i = 0; i < a->rows; i++) {
        for (uint32_t j = 0; j < b->cols; j++) {
            double sum = 0.0;
            for (uint32_t k = 0; k < a->cols; k++) {
                sum += a->data[i * a->cols + k] * b->data[k * b->cols + j];
            }
            out[i * out_cols + j] = sum;
        }
    }
    return 0;
}
