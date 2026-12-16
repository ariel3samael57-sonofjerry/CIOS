#include <stdint.h>

double kraken_mae_fitness(double entry, double low, double weight) {
    if (entry <= 0.0 || low >= entry) return 0.0;
    double mae = entry - low;
    return weight * (1.0 / (1.0 + mae));
}
