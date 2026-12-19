#ifndef CIOS_SKYNET_LINALG_H
#define CIOS_SKYNET_LINALG_H

#include <stddef.h>
#include <stdint.h>

/*
 * Computes determinant of a 2x2 matrix:
 * [ m[0] m[1] ]
 * [ m[2] m[3] ]
 */
static inline int64_t mat2_det(const int64_t m[4]) {
    return (m[0] * m[3]) - (m[1] * m[2]);
}

/*
 * Computes determinant of a 3x3 matrix in row-major order:
 * [ m[0] m[1] m[2] ]
 * [ m[3] m[4] m[5] ]
 * [ m[6] m[7] m[8] ]
 */
static inline int64_t mat3_det(const int64_t m[9]) {
    int64_t sub0 = (m[4] * m[8]) - (m[5] * m[7]);
    int64_t sub1 = (m[3] * m[8]) - (m[5] * m[6]);
    int64_t sub2 = (m[3] * m[7]) - (m[4] * m[6]);
    return (m[0] * sub0) - (m[1] * sub1) + (m[2] * sub2);
}

/*
 * Matrix determinant dispatcher for small fixed square matrices (dim = 2 or 3).
 * Returns 0 on unsupported dimensions.
 */
static inline int64_t mat_det(const int64_t *m, size_t dim) {
    if (dim == 2) {
        return mat2_det(m);
    } else if (dim == 3) {
        return mat3_det(m);
    }
    return 0;
}

#endif /* CIOS_SKYNET_LINALG_H */
