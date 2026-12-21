#include <stdint.h>

typedef struct {
    double x;
    double v;
} State;

typedef struct {
    double k;
    double c;
    double m;
} Params;

void spring_mass_step(State *s, const Params *p, double dt) {
    if (s == 0 || p == 0) return;
    if (p->m <= 0.0) return;

    double a = (-p->k * s->x - p->c * s->v) / p->m;
    s->v += a * dt;
    s->x += s->v * dt;
}

int main(void) {
    State s = {1.0, 0.0};
    Params p = {10.0, 0.1, 1.0};
    double dt = 0.01;

    for (int i = 0; i < 100; i++) {
        spring_mass_step(&s, &p, dt);
    }

    if (s.x < 0.9 && s.x > 0.8) {
        return 0;
    }
    return 1;
}
