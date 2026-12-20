/* SPDX-License-Identifier: MIT
 * Matrix transpose primitive for Skynet linear algebra library.
 * Freestanding C11 implementation, no external dependencies.
 */

#ifndef SKYNET_LINALG_TRANSPOSE_H
#define SKYNET_LINALG_TRANSPOSE_H

#include <stddef.h>

/* Simple dense matrix representation (row‑major order). */
typedef struct {
    size_t rows;   /* number of rows */
    size_t cols;   /* number of columns */
    float *data;   /* pointer to rows*cols elements */
} matrix_f32_t;

/* Transpose src matrix into dst.
 * dst must be pre‑allocated with rows = src->cols, cols = src->rows,
 * and a data buffer of at least src->rows * src->cols floats.
 * The function performs element‑wise copy; no overlap handling.
 */
static inline void matrix_f32_transpose(const matrix_f32_t *src,
                                        matrix_f32_t *dst)
{
    size_t i, j;
    for (i = 0; i < src->rows; ++i) {
        for (j = 0; j < src->cols; ++j) {
            dst->data[j * dst->cols + i] = src->data[i * src->cols + j];
        }
    }
}

#endif /* SKYNET_LINALG_TRANSPOSE_H */

