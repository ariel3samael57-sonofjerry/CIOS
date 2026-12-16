#include <stdint.h>

double constrained_fitness(double leverage, double max_leverage) {
    if (leverage > max_leverage) {
        return 0.0;
    }
    return 1.0 - (leverage / max_leverage);
}
