#include <stdint.h>
#include <stddef.h>

typedef struct {
    uint32_t rows;
    uint32_t cols;
    int32_t *data;
} Matrix;

static int32_t matmul(const Matrix *a, const Matrix *b, Matrix *out) {
    if (a->cols != b->rows) return -1;
    out->rows = a->rows;
    out->cols = b->cols;
    out->data = (int32_t*)__builtin_malloc(a->rows * b->cols * sizeof(int32_t));
    if (!out->data) return -1;

    for (uint32_t i = 0; i < a->rows; i++) {
        for (uint32_t j = 0; j < b->cols; j++) {
            int32_t sum = 0;
            for (uint32_t k = 0; k < a->cols; k++) {
                sum += a->data[i * a->cols + k] * b->data[k * b->cols + j];
            }
            out->data[i * b->cols + j] = sum;
        }
    }
    return 0;
}

int main(void) {
    const uint32_t N = 128;
    Matrix a = {N, N, (int32_t*)__builtin_malloc(N * N * sizeof(int32_t))};
    Matrix b = {N, N, (int32_t*)__builtin_malloc(N * N * sizeof(int32_t))};
    Matrix c = {0, 0, NULL};

    for (uint32_t i = 0; i < N * N; i++) {
        a.data[i] = (int32_t)(i % 100);
        b.data[i] = (int32_t)((i * 7) % 100);
    }

    if (matmul(&a, &b, &c) != 0) return 1;

    __builtin_free(a.data);
    __builtin_free(b.data);
    __builtin_free(c.data);
    return 0;
}
