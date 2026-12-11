#include <assert.h>
#include <math.h>

static double norm_fitness(double f, double wmin, double wmax) {
    if (wmax == wmin) return 0.5;
    return (f - wmin) / (wmax - wmin);
}

int main(void) {
    assert(fabs(norm_fitness(5.0, 0.0, 10.0) - 0.5) < 1e-9);
    assert(fabs(norm_fitness(0.0, 0.0, 10.0) - 0.0) < 1e-9);
    assert(fabs(norm_fitness(10.0, 0.0, 10.0) - 1.0) < 1e-9);
    assert(fabs(norm_fitness(3.0, 2.0, 2.0) - 0.5) < 1e-9);
    return 0;
}
