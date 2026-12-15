#include <stdint.h>

typedef struct {
    double m, c, k;
} units_t;

static double step(units_t *u, double x, double v, double dt) {
    double a = -(u->c * v + u->k * x) / u->m;
    return v + a * dt;
}

int main(void) {
    units_t u = {1.0, 0.1, 1.0};
    double x = 1.0, v = 0.0;
    for (int i = 0; i < 10; i++) {
        v = step(&u, x, v, 0.01);
        x += v * 0.01;
    }
    return (int)x;
}
