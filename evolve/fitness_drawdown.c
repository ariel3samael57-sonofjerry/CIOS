#include <stdint.h>

double evolve_fitness_drawdown(double peak, double trough) {
    if (peak <= 0.0) return 0.0;
    double dd = (peak - trough) / peak;
    return (dd > 0.5) ? 0.0 : (1.0 - dd);
}
