#include <stddef.h>

/* Skynet matrix transpose primitive (ENGRES linalg) */
void skynet_transpose(double *dst, const double *src, size_t n)
{
    for (size_t i = 0; i < n; ++i) {
        for (size_t j = 0; j < n; ++j) {
            dst[j * n + i] = src[i * n + j];
        }
    }
}
#include <stddef.h>

void matrix_transpose(int *dst, const int *src, size_t rows, size_t cols) {
    for (size_t i = 0; i < rows; ++i)
        for (size_t j = 0; j < cols; ++j)
            dst[j * rows + i] = src[i * cols + j];
}

static int tv_in[6] = {1,2,3,4,5,6};
static int tv_exp[6] = {1,4,2,5,3,6};
