#include <stdint.h>
double kraken_fitness(double ret, double turnover, double lambda) {
    return ret - lambda * turnover;
}
