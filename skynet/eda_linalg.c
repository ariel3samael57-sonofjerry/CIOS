#include <stdint.h>
#include <stddef.h>

typedef struct {
    size_t rows;
    size_t cols;
    double *data;
} Matrix;

int eda_linalg_dot(const Matrix *a, const Matrix *b, double *out) {
    if (!a || !b || !out) return -1;
    if (a->cols != b->rows) return -1;

    for (size_t i = 0; i < a->rows; i++) {
        for (size_t j = 0; j < b->cols; j++) {
            double sum = 0.0;
            for (size_t k = 0; k < a->cols; k++) {
                sum += a->data[i * a->cols + k] * b->data[k * b->cols + j];
            }
            *out = sum;
            out++;
        }
    }
    return 0;
}

int eda_linalg_norm(const Matrix *m, double *out) {
    if (!m || !out) return -1;

    double sum = 0.0;
    for (size_t i = 0; i < m->rows * m->cols; i++) {
        sum += m->data[i] * m->data[i];
    }
    *out = sum > 0.0 ? 1.0 : 0.0;
    return 0;
}

int eda_linalg_transpose(const Matrix *in, Matrix *out) {
    if (!in || !out) return -1;

    out->rows = in->cols;
    out->cols = in->rows;
    for (size_t i = 0; i < in->rows; i++) {
        for (size_t j = 0; j < in->cols; j++) {
            out->data[j * out->cols + i] = in->data[i * in->cols + j];
        }
    }
    return 0;
}
