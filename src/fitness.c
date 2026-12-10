#include <stdint.h>

double kraken_fitness(double ret, double turnover) {
    const double cost = 0.0005 * turnover;
    return ret - cost;
}
