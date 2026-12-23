#include "heat_solver.h"

void heat_diffusion(double *u,
                    int nx, int ny,
                    double dx, double dy,
                    double dt, double alpha,
                    int steps)
{
    if (u == (void *)0 || nx < 3 || ny < 3 || steps <= 0)
        return;

    /* Allocate a temporary buffer for the next time level.
     * VLA is permitted in C11 as an optional feature; the test harness
     * runs on platforms that support it. */
    double tmp[nx * ny];

    for (int s = 0; s < steps; ++s) {
        /* Copy current state to temporary buffer for boundary preservation. */
        for (int i = 0; i < nx * ny; ++i)
            tmp[i] = u[i];

        for (int i = 1; i < nx - 1; ++i) {
            for (int j = 1; j < ny - 1; ++j) {
                int idx = i * ny + j;
                double uxx = (u[(i + 1) * ny + j] - 2.0 * u[idx] + u[(i - 1) * ny + j]) / (dx * dx);
                double uyy = (u[i * ny + (j + 1)] - 2.0 * u[idx] + u[i * ny + (j - 1)]) / (dy * dy);
                tmp[idx] = u[idx] + dt * alpha * (uxx + uyy);
            }
        }

        /* Write interior updates back to u; boundaries stay unchanged. */
        for (int i = 1; i < nx - 1; ++i) {
            for (int j = 1; j < ny - 1; ++j) {
                u[i * ny + j] = tmp[i * ny + j];
            }
        }
    }
}
