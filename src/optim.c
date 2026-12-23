/* Minimal optimization solvers for freestanding C11.
 * Provides gradient descent and Newton's method steps.
 * No external dependencies; works with plain arrays.
 */
#include <stddef.h>

/* Perform one gradient descent step.
 * x   : parameter vector, updated in place.
 * grad: gradient vector (same length as x).
 * lr  : learning rate (step size).
 * n   : length of vectors.
 */
static inline void gradient_descent_step(double *x, const double *grad, double lr, size_t n)
{
    for (size_t i = 0; i < n; ++i) {
        x[i] -= lr * grad[i];
    }
}

/* Solve a linear system Ax
