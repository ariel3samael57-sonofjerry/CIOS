#include <stdint.h>

typedef struct {
    double x;
    double v;
    double a;
} Vec1D;

void physics_step(Vec1D *s, double dt) {
    if (s == 0) return;
    s->x += s->v * dt + 0.5 * s->a * dt * dt;
    s->v += s->a * dt;
}

void physics_init(Vec1D *s, double x0, double v0, double a0) {
    if (s == 0) return;
    s->x = x0;
    s->v = v0;
    s->a = a0;
}

double physics_get_x(const Vec1D *s) {
    if (s == 0) return 0.0;
    return s->x;
}

double physics_get_v(const Vec1D *s) {
    if (s == 0) return 0.0;
    return s->v;
}
