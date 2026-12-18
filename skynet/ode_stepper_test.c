#include <stdint.h>

typedef struct { double v; } unit_t;

static unit_t ode_step(unit_t y, double dt) {
    unit_t r = { y.v + dt };
    return r;
}

int main(void) {
    unit_t y = { 0.0 };
    for (int i = 0; i < 3; i++) {
        y = ode_step(y, 0.1);
    }
    return (y.v > 0.0) ? 0 : 1;
}
