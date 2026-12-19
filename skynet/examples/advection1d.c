/* 1D Advection Simulator - exercises numerics stdlib */
/* Paper/testnet only. No mainnet, no real wallets, no secrets. */

#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>

#include "skynet/numerics.h"

#define NX 256
#define NT 500
#define CFL 0.5
#define C 1.0

static double u0[NX];
static double u1[NX];
static double x[NX];

static void init_grid(void)
{
    double dx = 1.0 / (NX - 1);
    for (size_t i = 0; i < NX; i++) {
        x[i] = i * dx;
        u0[i] = exp(-100.0 * (x[i] - 0.5) * (x[i] - 0.5));
    }
}

static void upwind_step(const double *restrict u_in, double *restrict u_out, double dt, double dx)
{
    double cfl = C * dt / dx;
    u_out[0] = u_in[0];
    u_out[NX - 1] = u_in[NX - 1];
    for (size_t i = 1; i < NX - 1; i++) {
        u_out[i] = u_in[i] - cfl * (u_in[i] - u_in[i - 1]);
    }
}

static void lax_friedrichs_step(const double *restrict u_in, double *restrict u_out, double dt, double dx)
{
    double cfl = C * dt / dx;
    u_out[0] = 0.5 * (u_in[1] + u_in[0]) - 0.5 * cfl * (u_in[1] - u_in[0]);
    u_out[NX - 1] = 0.5 * (u_in[NX - 1] + u_in[NX - 2]) - 0.5 * cfl * (u_in[NX - 1] - u_in[NX - 2]);
    for (size_t i = 1; i < NX - 1; i++) {
        u_out[i] = 0.5 * (u_in[i + 1] + u_in[i - 1]) - 0.5 * cfl * (u_in[i + 1] - u_in[i - 1]);
    }
}

static double l2_error(const double *restrict u_num, const double *restrict u_exact)
{
    double sum = 0.0;
    double dx = 1.0 / (NX - 1);
    for (size_t i = 0; i < NX; i++) {
        double diff = u_num[i] - u_exact[i];
        sum += diff * diff;
    }
    return sqrt(sum * dx);
}

static void exact_solution(double *restrict u_exact, double t)
{
    for (size_t i = 0; i < NX; i++) {
        double xi = x[i] - C * t;
        xi = fmod(xi, 1.0);
        if (xi < 0) xi += 1.0;
        u_exact[i] = exp(-100.0 * (xi - 0.5) * (xi - 0.5));
    }
}

int main(void)
{
    double dx = 1.0 / (NX - 1);
    double dt = CFL * dx / C;
    double t = 0.0;
    double exact[NX];

    init_grid();
    memcpy(u1, u0, sizeof(u0));

    printf("1D Advection: NX=%d NT=%d CFL=%.2f C=%.1f\n", NX, NT, CFL, C);
    printf("dx=%.6f dt=%.6f\n", dx, dt);

    for (int step = 0; step < NT; step++) {
        lax_friedrichs_step(u0, u1, dt, dx);
        double *tmp = u0;
        u0 = u1;
        u1 = tmp;
        t += dt;
    }

    exact_solution(exact, t);
    double err = l2_error(u0, exact);
    printf("Final time t=%.3f L2 error=%.6e\n", t, err);

    if (err < 0.1) {
        printf("PASS: error within tolerance\n");
        return 0;
    } else {
        printf("FAIL: error exceeds tolerance\n");
        return 1;
    }
}
