#include <stdint.h>

void skynet_matrix_transpose(uint32_t *dst, const uint32_t *src, uint32_t rows, uint32_t cols) {
    for (uint32_t r = 0; r < rows; r++) {
        for (uint32_t c = 0; c < cols; c++) {
            dst[c * rows + r] = src[r * cols + c];
        }
    }
}

void skynet_matrix_transpose_inplace(uint32_t *m, uint32_t n) {
    for (uint32_t i = 0; i < n; i++) {
        for (uint32_t j = i + 1; j < n; j++) {
            uint32_t tmp = m[i * n + j];
            m[i * n + j] = m[j * n + i];
            m[j * n + i] = tmp;
        }
    }
}
