#include <stdint.h>

double cios_fitness(double win_rate, double profit_factor) {
    return 0.55 * win_rate + 0.45 * profit_factor;
}
