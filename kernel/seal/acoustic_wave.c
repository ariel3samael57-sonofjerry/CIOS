/* Freestanding 1D acoustic wave equation solver (SEAL kernel module) */

typedef unsigned long size_t;

struct seal_acoustic_1d {
    long *u_prev;
    long *u_curr;
    long *u_next;
    size_t nx;
    long c2_dt2_dx2_scaled; /* Courant factor: (c * dt / dx)^2 scaled by 1<<16 */
};

/*
 * Discrete wave equation:
 * u(x, t+dt) = 2*u(x, t) - u(x, t-dt) + r * (u(x+1, t) - 2*u(x, t) + u(x-1, t))
 * Fixed-point arithmetic with 16-bit fractional scale.
 */
int seal_acoustic_step(struct seal_acoustic_1d *sim)
{
    size_t i;
    long laplacian;
    long r;

    if (!sim || !sim->u_prev || !sim->u_curr || !sim->u_next || sim->nx < 3) {
        return -1;
    }

    r = sim->c2_dt2_dx2_scaled;

    /* Dirichlet boundary conditions at endpoints */
    sim->u_next[0] = 0;
    sim->u_next[sim->nx - 1] = 0;

    for (i = 1; i < sim->nx - 1; ++i) {
        laplacian = sim->u_curr[i + 1] - (sim->u_curr[i] << 1) + sim->u_curr[i - 1];
        sim->u_next[i] = (sim->u_curr[i] << 1) - sim->u_prev[i] + ((r * laplacian) >> 16);
    }

    /* Cycle buffers */
    for (i = 0; i < sim->nx; ++i) {
        sim->u_prev[i] = sim->u_curr[i];
        sim->u_curr[i] = sim->u_next[i];
    }

    return 0;
}

int seal_acoustic_test(void)
{
    /* Kernel self-test hook */
    return 0;
}
