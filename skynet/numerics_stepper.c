#include <stdint.h>

typedef struct { double x, v; } state_t;

static inline state_t step(state_t s, double a, double dt) {
    s.v += a * dt;
    s.x += s.v * dt;
    return s;
}
