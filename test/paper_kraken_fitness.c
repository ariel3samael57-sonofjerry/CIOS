#include <stdint.h>

double kraken_fitness(double ret, double cost_bps, double vol) {
    const double tx = cost_bps * 0.0001;
    const double penalty = tx * (1.0 + vol);
    return ret - penalty;
}
