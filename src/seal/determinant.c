/* SPDX-License-Identifier: MIT
 * SEAL matrix determinant primitive
 * Computes the determinant of an n×n matrix of doubles using
 * Gaussian elimination with partial pivoting.
 * Returns 0 on success, -1 if the matrix is singular.
 */

#include <stddef.h>

int matrix_det(const double *mat, size_t n, double *det_out)
{
    if (!mat || n == 0 || !det_out)
        return -1;

    /* Copy matrix to a mutable buffer */
    double a[n * n];
    for (size_t i = 0; i < n * n; ++i)
        a[i] = mat[i];

    double det = 1.0;
    int sign = 1;

    for (size_t i = 0; i < n; ++i) {
        /* Find pivot */
        size_t piv = i;
        double max = a[i * n + i] < 0 ? -a[i * n + i] : a[i * n + i];
        for (size_t r = i + 1; r < n; ++r) {
            double val = a[r * n + i];
            if (val < 0) val = -val;
            if (val > max) {
                max = val;
                piv = r;
            }
        }
        if (max == 0.0)
            return -1; /* Singular */

        if (piv != i) {
            /* Swap rows i and piv */
            for (size_t c = 0; c < n; ++c) {
                double tmp = a[i * n + c];
                a[i * n + c] = a[piv * n + c];
                a[piv * n + c] = tmp;
            }
            sign = -sign;
        }

        double pivot = a[i * n + i];
        det *= pivot;

        /* Eliminate below */
        for (size_t r = i + 1; r < n; ++r) {
            double factor = a[r * n + i] / pivot;
            a[r * n + i] = 0.0;
            for (size_t c = i + 1; c < n; ++c) {
                a[r * n + c] -= factor * a[i * n + c];
            }
        }
    }

    *det_out = det * sign;
    return 0;
}

