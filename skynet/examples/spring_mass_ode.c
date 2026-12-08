/* simple ODE stepper for spring-mass (ENGRES) */
#include <stdint.h>

typedef struct { double x, v; } state_t;

static inline state_t step(state_t s, double dt, double k, double m) {
    double a = -k * s.x / m;
    s.v += a * dt;
    s.x += s.v * dt;
    return s;
}
