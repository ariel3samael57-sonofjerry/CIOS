/* 1D linear advection simulator using upwind finite difference.
 * Parameters:
 *   u      - input array of length n (current state)
 *   u_new  - output array of length n (next state)
 *   c      - advection speed (positive => rightward)
 *   dt     - time step
 *   dx     - spatial grid spacing
 *   n      - number of grid points
 *
 * The scheme: u_new[i] = u[i] - (c*dt/dx) * (u[i] - u[i-1])
 * with periodic boundary conditions.
 */
void advect_1d(const double *u, double *u_new, double c, double dt, double dx, int n)
{
    if (n <= 0) return;
    double coeff = c * dt / dx;
    /* first point uses last point for periodic wrap */
    u_new[0] = u[0] - coeff * (u[0] - u[n-1]);
    for (int i = 1; i < n; ++i) {
        u_new[i] = u[i] - coeff * (u[i] - u[i-1]);
    }
}

/* Simple driver for testing purposes (not part of kernel build).
 * Compiles only when TEST_ADVECTION is defined.
 */
#ifdef TEST_ADVECTION
#include <stdio.h>
int main(void)
{
    const int n = 8;
    double u[n];
    double u_new[n];
    for (int i = 0; i < n; ++i) u[i] = (i == 0) ? 1.0 : 0.0; /* initial pulse */
    advect_1d(u, u_new, 1.0, 0.1, 0.2, n);
    for (int i = 0; i < n; ++i) printf("%g ", u_new[i]);
    printf("\n");
    return 0;
}
#endif

