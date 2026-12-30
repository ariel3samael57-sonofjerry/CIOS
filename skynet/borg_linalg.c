#include <stdint.h>
#include <stddef.h>

typedef struct {
    uint32_t rows;
    uint32_t cols;
    float *data;
} Matrix;

int borg_linalg_dot(const Matrix *a, const Matrix *b, float *out) {
    if (!a || !b || !out) return -1;
    if (a->cols != b->rows) return -1;
    if (a->rows == 0 || b->cols == 0) return -1;

    for (uint32_t i = 0; i < a->rows; i++) {
        float sum = 0.0f;
        for (uint32_t k = 0; k < a->cols; k++) {
            sum += a->data[i * a->cols + k] * b->data[k * b->cols + i];
        }
        *out = sum;
        out++;
    }
    return 0;
}

int borg_linalg_norm(const Matrix *m, float *out) {
    if (!m || !out) return -1;
    float sum = 0.0f;
    size_t total = (size_t)m->rows * m->cols;
    for (size_t i = 0; i < total; i++) {
        sum += m->data[i] * m->data[i];
    }
    *out = (float)sqrtf(sum);
    return 0;
}
