#include <stdint.h>
#include <stddef.h>

typedef struct {
    float *u;
    float *u_next;
    size_t n;
    float dt;
    float dx;
} engres_heat1d_t;

static void engres_heat1d_init(engres_heat1d_t *s, size_t n, float dt, float dx) {
    s->n = n;
    s->dt = dt;
    s->dx = dx;
    s->u = (float*)0;
    s->u_next = (float*)0;
}

static void engres_heat1d_step(engres_heat1d_t *s) {
    size_t i;
    float r = s->dt / (s->dx * s->dx);
    for (i = 0; i < s->n; i++) {
        float left = (i > 0) ? s->u[i-1] : s->u[i];
        float right = (i < s->n - 1) ? s->u[i+1] : s->u[i];
        s->u_next[i] = s->u[i] + r * (left - 2.0f * s->u[i] + right);
    }
    {
        float *tmp = s->u;
        s->u = s->u_next;
        s->u_next = tmp;
    }
}

int main(void) {
    engres_heat1d_t s;
    float u[10] = {0.0f, 0.0f, 0.0f, 0.0f, 1.0f, 0.0f, 0.0f, 0.0f, 0.0f, 0.0f};
    float u_next[10] = {0.0f};
    s.u = u;
    s.u_next = u_next;
    s.n = 10;
    s.dt = 0.01f;
    s.dx = 1.0f;
    engres_heat1d_step(&s);
    return 0;
}
