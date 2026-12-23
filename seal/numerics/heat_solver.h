#ifndef SEAL_NUMERICS_HEAT_SOLVER_H
#define SEAL_NUMERICS_HEAT_SOLVER_H

/* Solve the heat diffusion equation on a 2‑D grid using an explicit
 * finite‑difference scheme.
 *
 * Parameters
 *   u      – pointer to a contiguous nx × ny array (row‑major) containing
 *            the initial temperature field. The array is updated in‑place.
 *   nx, ny – grid dimensions (must be ≥ 3 for interior updates).
 *   dx, dy – spatial step sizes in the x and y directions.
 *   dt     – time step size.
 *   alpha  – thermal diffusivity.
 *   steps  – number of time steps to advance.
 */
void heat_diffusion(double *u,
                    int nx, int ny,
                    double dx, double dy,
                    double dt, double alpha,
                    int steps);

#endif /* SEAL_NUMERICS_HEAT_SOLVER_H */
