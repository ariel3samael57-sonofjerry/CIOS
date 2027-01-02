#include "cios.h"

void sim_step(control_state *s, double dt) {
    if (!s) return;
    s->pos += s->vel * dt;
    s->vel += s->acc * dt;
    s->acc = -s->pos * 0.1; /* simple spring */
}
