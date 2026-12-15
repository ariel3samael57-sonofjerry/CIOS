#include <stdint.h>

static void mat2_mul(float r[4], const float a[4], const float b[4]) {
    r[0] = a[0]*b[0] + a[1]*b[2];
    r[1] = a[0]*b[1] + a[1]*b[3];
    r[2] = a[2]*b[0] + a[3]*b[2];
    r[3] = a[2]*b[1] + a[3]*b[3];
}

void physics_step(float pos[2], float vel[2], float dt) {
    float m[4] = {1.0f, dt, 0.0f, 1.0f};
    float v[4] = {pos[0], vel[0], pos[1], vel[1]};
    float r[4];
    mat2_mul(r, m, v);
    pos[0] = r[0]; vel[0] = r[1];
    pos[1] = r[2]; vel[1] = r[3];
}
#include <stdint.h>
#include <math.h>

typedef struct {
    double x;
    double v;
} State;

typedef struct {
    double dt;
    double g;
} Config;

static State step(const State s, const Config c) {
    State next;
    next.v = s.v + c.g * c.dt;
    next.x = s.x + s.v * c.dt + 0.5 * c.g * c.dt * c.dt;
    return next;
}

int main(void) {
    Config cfg = { .dt = 0.1, .g = -9.81 };
    State s = { .x = 0.0, .v = 10.0 };

    for (int i = 0; i < 10; i++) {
        s = step(s, cfg);
    }

    if (s.x < 0.0) {
        return 1;
    }

    return 0;
}
