#include <stdint.h>

static double fitness(double ret, double dd, double w) {
    if (dd < 0.0) dd = 0.0;
    return ret - w * dd;
}

int main(void) {
    (void)fitness(0.1, 0.05, 2.0);
    return 0;
}
double evolve_fitness(double base, double corr) {
    if (corr < 0.0) corr = 0.0;
    if (corr > 1.0) corr = 1.0;
    return base * (1.0 - 0.25 * corr);
}
