#include <stdint.h>
#include <stddef.h>

typedef struct {
    double x;
    double v;
} engres_state_t;

typedef struct {
    double dt;
    double k;
    double c;
} engres_params_t;

static void engres_step(engres_state_t *s, const engres_params_t *p, double force) {
    if (!s || !p) return;
    double a = (force - p->c * s->v - p->k * s->x);
    s->v += a * p->dt;
    s->x += s->v * p->dt;
}

int engres_simulate(engres_state_t *s, const engres_params_t *p, double force, int steps) {
    if (!s || !p || steps < 0) return -1;
    for (int i = 0; i < steps; i++) {
        engres_step(s, p, force);
    }
    return 0;
}

/* Test harness (freestanding, no libc) */
#if defined(ENGRES_TEST)
int main(void) {
    engres_state_t s = {0.0, 0.0};
    engres_params_t p = {0.01, 1.0, 0.1};
    int rc = engres_simulate(&s, &p, 1.0, 10);
    if (rc != 0) return 1;
    if (s.x <= 0.0) return 2;
    if (s.v <= 0.0) return 3;
    return 0;
}
#endif
void engres_step(double *pos, double *vel, double dt) {
    *pos += *vel * dt;
}
