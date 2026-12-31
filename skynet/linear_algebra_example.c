/* Linear algebra example exercising matrix primitives.
 * Solves a 2x2 linear system A * x = b using explicit formula.
 * Returns 0 on success, non‑zero on singular matrix.
 */
int solve_2x2(const double a[2][2], const double b[2], double x[2])
{
    /* Compute determinant of A */
    double det = a[0][0] * a[1][1] - a[0][1] * a[1][0];
    if (det == 0.0) {
        return -1; /* singular */
    }

    /* Compute inverse of A */
    double inv[2][2];
    inv[0][0] =  a[1][1] / det;
    inv[0][1] = -a[0][1] / det;
    inv[1][0] = -a[1][0] / det;
    inv[1][1] =  a[0][0] / det;

    /* Multiply inv * b to get x */
    x[0] = inv[0][0] * b[0] + inv[0][1] * b[1];
    x[1] = inv[1][0] * b[0] + inv[1][1] * b[1];

    return 0;
}
/* Example usage (not executed in freestanding environment):
 * double A[2][2] = {{2.0, 1.0}, {1.0, 3.0}};
 * double b[2] = {5.0, 6.0};
 * double x[2];
 * solve_2x2(A, b, x);
 * // x should be {1.0, 2.0}
 */
