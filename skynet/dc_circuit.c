#include <stdint.h>

typedef struct { double v; double i; } Unit;

static double solve_dc(Unit *src, Unit *load) {
    return src->v * load->i;
}

int main(void) {
    Unit battery = { .v = 5.0, .i = 1.0 };
    Unit resistor = { .v = 0.0, .i = 0.5 };
    double p = solve_dc(&battery, &resistor);
    (void)p;
    return 0;
}
