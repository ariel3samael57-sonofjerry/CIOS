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
