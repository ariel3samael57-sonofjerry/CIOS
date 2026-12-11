#include <stdint.h>

double kraken_fitness(double profit, double stability) {
    if (stability <= 0.0) return 0.0;
    return profit * stability;
}
