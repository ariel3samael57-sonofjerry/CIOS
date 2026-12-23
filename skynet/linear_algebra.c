/* Linear algebra benchmark stub for Skynet */
/* Freestanding C11 implementation, no libc dependencies */

#include <stddef.h>

/* Compute Euclidean norm of a vector v of length n.
   Uses Newton's method for square root to stay freestanding. */
double vector_norm(const double *v, size_t n)
{
    double sum = 0.0;
    for (size_t i = 0; i < n; ++i) {
        sum += v[i] * v[i];
    }
    if (sum == 0.0) {
        return 0.0;
    }
    /* Initial guess */
    double x = sum;
    /* Perform a few iterations of Newton's method */
    for (int i = 0; i < 10; ++i) {
        x = 0.5 * (x + sum / x);
    }
    return x;
}

/* Multiply two N x N matrices A and B, store result in C.
   Matrices are stored in row-major order. */
void matrix_mul(const double *A, const double *B, double *C, size_t N)
{
    for (size_t i = 0; i < N; ++i) {
        for (size_t j = 0; j < N; ++j) {
            double acc = 0.0;
            for (size_t k = 0; k < N; ++k) {
                acc += A[i * N + k] * B[k * N + j];
            }
            C[i * N + j] = acc;
        }
    }
}

/* Simple benchmark entry point.
   Returns 0 on success; callers may time the function externally. */
int linear_algebra_benchmark(void)
{
    /* Example: compute norm of a 3‑element vector */
    double v[3] = {1.0, 2.0, 2.0};
    double n = vector_norm(v, 3);
    (void)n; /* suppress unused warning */

    /* Example: multiply two 2×2 matrices */
    double A[4] = {1, 2, 3, 4};
    double B[4] = {5, 6, 7, 8};
    double C[4];
    matrix_mul(A, B, C, 2);
    (void)C;
    return 0;
}

