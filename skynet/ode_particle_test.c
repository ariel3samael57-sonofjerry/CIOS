#include "skynet.h"

int ode_step(particle_system *ps, double dt) {
    for (size_t i = 0; i < ps->n; i++) {
        ps->p[i].v += ps->p[i].a * dt;
        ps->p[i].x += ps->p[i].v * dt;
    }
    return 0;
}

int main(void) { return ode_step(NULL, 0.0); }
