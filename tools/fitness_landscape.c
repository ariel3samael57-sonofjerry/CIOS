#include <stdint.h>

static double fitness(double x, double y) {
    return (x*x + y*y) * (1.0 + 0.1*(x*y));
}

void plot_surface(uint32_t steps, double scale) {
    for (uint32_t i = 0; i < steps; i++) {
        double x = (i - steps/2) * scale / steps;
        for (uint32_t j = 0; j < steps; j++) {
            double y = (j - steps/2) * scale / steps;
            double z = fitness(x, y);
            (void)z; /* emit (x,y,z) to host log */
        }
    }
}
