#include <math.h>

double kraken_bot_fitness(double returns[], size_t n, double max_dd) {
    double mean = 0.0, var = 0.0, sharpe;
    for (size_t i = 0; i < n; i++) { mean += returns[i]; var += returns[i]*returns[i]; }
    mean /= n; var = var/n - mean*mean;
    sharpe = (var > 0.0) ? mean / sqrt(var) : 0.0;
    return (max_dd > 0.0) ? sharpe / (1.0 + max_dd) : sharpe;
}
