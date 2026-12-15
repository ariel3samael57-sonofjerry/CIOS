#include <stdint.h>

typedef struct {
    double value;
    uint32_t unit; /* 0:sec 1:ms 2:us */
} time_t;

static inline double step(time_t *t, double dt) {
    if (t->unit == 1) dt *= 0.001;
    else if (t->unit == 2) dt *= 0.000001;
    t->value += dt;
    return t->value;
}

int main(void) {
    time_t t = {0.0, 0};
    double r = step(&t, 1.0);
    return (r == 1.0) ? 0 : 1;
}
