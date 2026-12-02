#include <stdint.h>

typedef struct { int32_t rows; int32_t cols; int32_t *data; } mat_t;

void mat_mul(const mat_t *a, const mat_t *b, mat_t *c) {
    for (int32_t i = 0; i < a->rows; i++) {
        for (int32_t j = 0; j < b->cols; j++) {
            int32_t s = 0;
            for (int32_t k = 0; k < a->cols; k++) {
                s += a->data[i * a->cols + k] * b->data[k * b->cols + j];
            }
            c->data[i * c->cols + j] = s;
        }
    }
}
