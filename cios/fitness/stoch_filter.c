#include <stdint.h>

double stoch_crossover(double k, double d) {
    if (k > 80.0 && d > 80.0) return -1.0;
    if (k < 20.0 && d < 20.0) return 1.0;
    if (k > d) return 1.0;
    if (k < d) return -1.0;
    return 0.0;
}
