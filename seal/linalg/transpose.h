#ifndef SEAL_LINALG_TRANSPOSE_H
#define SEAL_LINALG_TRANSPOSE_H

#include <stddef.h>

/* Transpose a matrix of floats (row‑major layout).
 * src: pointer to input matrix of size rows×cols.
 * dst: pointer to output matrix of size cols×rows.
 * The function writes dst[c*rows + r] = src[r*cols + c].
 */
static inline void seal_transpose_f32(const float *src, float *dst,
                                      size_t rows, size_t cols)
{
    for (size_t r = 0; r < rows; ++r) {
        for (size_t c = 0; c < cols; ++c) {
            dst[c * rows + r] = src[r * cols + c];
        }
    }
}

/* Transpose a matrix of doubles (row‑major layout). */
static inline void seal_transpose_f64(const double *src, double *dst,
                                      size_t rows, size_t cols)
{
    for (size_t r = 0; r < rows; ++r) {
        for (size_t c = 0; c < cols; ++c) {
            dst[c * rows + r] = src[r * cols + c];
        }
    }
}

#endif /* SEAL_LINALG_TRANSPOSE_H */
