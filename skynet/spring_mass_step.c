#include <stdint.h>

typedef struct { double pos, vel; } state_t;

static inline state_t spring_step(state_t s, double k, double m, double dt) {
    double a = -k * s.pos / m;
    s.vel += a * dt;
    s.pos += s.vel * dt;
    return s;
}
