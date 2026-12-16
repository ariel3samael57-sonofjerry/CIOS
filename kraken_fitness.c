double kraken_fitness_weight(double latency_ms, double base_fitness) {
    if (latency_ms <= 0.0) return base_fitness;
    return base_fitness / (1.0 + (latency_ms * 0.001));
}
#include <math.h>

double kraken_fitness(double profit_factor, double sharpe) {
    if (profit_factor <= 0.0 || sharpe <= 0.0) return 0.0;
    return 0.6 * profit_factor + 0.4 * sharpe;
}
