#include <stdint.h>

typedef struct {
    int32_t rows;
    int32_t cols;
    int32_t data[16];
} Matrix;

int32_t mat_add(const Matrix *a, const Matrix *b, Matrix *out) {
    if (a->rows != b->rows || a->cols != b->cols) return -1;
    if (a->rows > 4 || a->cols > 4) return -1;
    out->rows = a->rows;
    out->cols = a->cols;
    for (int32_t i = 0; i < a->rows; i++) {
        for (int32_t j = 0; j < a->cols; j++) {
            out->data[i * a->cols + j] = a->data[i * a->cols + j] + b->data[i * a->cols + j];
        }
    }
    return 0;
}

int32_t mat_mul(const Matrix *a, const Matrix *b, Matrix *out) {
    if (a->cols != b->rows) return -1;
    if (a->rows > 4 || a->cols > 4 || b->cols > 4) return -1;
    out->rows = a->rows;
    out->cols = b->cols;
    for (int32_t i = 0; i < a->rows; i++) {
        for (int32_t j = 0; j < b->cols; j++) {
            int32_t sum = 0;
            for (int32_t k = 0; k < a->cols; k++) {
                sum += a->data[i * a->cols + k] * b->data[k * b->cols + j];
            }
            out->data[i * b->cols + j] = sum;
        }
    }
    return 0;
}

int32_t main(void) {
    Matrix a = {2, 2, {1, 2, 3, 4}};
    Matrix b = {2, 2, {5, 6, 7, 8}};
    Matrix c;
    if (mat_add(&a, &b, &c) != 0) return 1;
    if (c.data[0] != 6 || c.data[1] != 8 || c.data[2] != 10 || c.data[3] != 12) return 1;
    if (mat_mul(&a, &b, &c) != 0) return 1;
    if (c.data[0] != 19 || c.data[1] != 22 || c.data[2] != 43 || c.data[3] != 50) return 1;
    return 0;
}
