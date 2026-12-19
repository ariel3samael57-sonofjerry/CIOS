/* Mass-spring system simulation for Skynet */
#include <stdint.h>
#include <stddef.h>

typedef struct {
    double mass;
    double k;
    double c;
    double x;
    double v;
} mass_spring_t;

void mass_spring_init(mass_spring_t *sys, double mass, double k, double c,
                      double x0, double v0)
{
    sys->mass = mass;
    sys->k = k;
    sys->c = c;
    sys->x = x0;
    sys->v = v0;
}

void mass_spring_step(mass_spring_t *sys, double dt)
{
    double a = (-sys->k * sys->x - sys->c * sys->v) / sys->mass;
    sys->v += a * dt;
    sys->x += sys->v * dt;
}

double mass_spring_energy(const mass_spring_t *sys)
{
    double ke = 0.5 * sys->mass * sys->v * sys->v;
    double pe = 0.5 * sys->k * sys->x * sys->x;
    return ke + pe;
}

void mass_spring_simulate(mass_spring_t *sys, double dt, uint64_t steps,
                          double *out_x, double *out_v, double *out_e)
{
    for (uint64_t i = 0; i < steps; i++) {
        if (out_x) out_x[i] = sys->x;
        if (out_v) out_v[i] = sys->v;
        if (out_e) out_e[i] = mass_spring_energy(sys);
        mass_spring_step(sys, dt);
    }
}

/* Analytical solution for undamped case (c=0) */
double mass_spring_analytical_x(const mass_spring_t *sys, double t)
{
    double omega = __builtin_sqrt(sys->k / sys->mass);
    return sys->x * __builtin_cos(omega * t) +
           (sys->v / omega) * __builtin_sin(omega * t);
}

double mass_spring_analytical_v(const mass_spring_t *sys, double t)
{
    double omega = __builtin_sqrt(sys->k / sys->mass);
    return -sys->x * omega * __builtin_sin(omega * t) +
            sys->v * __builtin_cos(omega * t);
}
--- a/skynet/mass_spring.h
++ b/skynet/mass_spring.h
#ifndef SKYNET_MASS_SPRING_H
#define SKYNET_MASS_SPRING_H

#include <stdint.h>
#include <stddef.h>

typedef struct {
    double mass;
    double k;
    double c;
    double x;
    double v;
} mass_spring_t;

void mass_spring_init(mass_spring_t *sys, double mass, double k, double c,
                      double x0, double v0);
void mass_spring_step(mass_spring_t *sys, double dt);
double mass_spring_energy(const mass_spring_t *sys);
void mass_spring_simulate(mass_spring_t *sys, double dt, uint64_t steps,
                          double *out_x, double *out_v, double *out_e);
double mass_spring_analytical_x(const mass_spring_t *sys, double t);
double mass_spring_analytical_v(const mass_spring_t *sys, double t);

#endif
--- a/skynet/test_mass_spring.c
++ b/skynet/test_mass_spring.c
#include "mass_spring.h"
#include <stdio.h>
#include <math.h>

int main(void)
{
    mass_spring_t sys;
    mass_spring_init(&sys, 1.0, 4.0, 0.0, 1.0, 0.0);

    double dt = 0.001;
    uint64_t steps = 10000;
    double max_err = 0.0;

    for (uint64_t i = 0; i < steps; i++) {
        double t = i * dt;
        double x_num = sys.x;
        double x_ana = mass_spring_analytical_x(&sys, t);
        double err = fabs(x_num - x_ana);
        if (err > max_err) max_err = err;
        mass_spring_step(&sys, dt);
    }

    printf("Max position error: %e\n", max_err);

    mass_spring_init(&sys, 1.0, 4.0, 0.0, 1.0, 0.0);
    double e0 = mass_spring_energy(&sys);

    for (uint64_t i = 0; i < steps; i++) {
        mass_spring_step(&sys, dt);
    }

    double ef = mass_spring_energy(&sys);
    printf("Energy drift: %e (initial=%e, final=%e)\n", fabs(ef - e0), e0, ef);

    return (max_err < 1e-3 && fabs(ef - e0) < 1e-3) ? 0 : 1;
}
--- a/skynet/Makefile
++ b/skynet/Makefile
CC = clang
CFLAGS = -std=c11 -O2 -Wall -Wextra -Werror -ffreestanding -nostdlib

all: test_mass_spring

test_mass_spring: mass_spring.c test_mass_spring.c
	$(CC) $(CFLAGS) -o $@ $^ -lm

clean:
	rm -f test_mass_spring

.PHONY: all clean
--- a/.github/workflows/skynet.yml
++ b/.github/workflows/skynet.yml
name: Skynet Mass-Spring
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Build and test
        run: |
          cd skynet
          make clean
          make
          ./test_mass_spring

