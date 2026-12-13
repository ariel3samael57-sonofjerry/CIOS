#include <math.h>

double kraken_fitness(double profit_factor, double sharpe) {
    if (profit_factor <= 0.0 || sharpe <= 0.0) return 0.0;
    return 0.6 * profit_factor + 0.4 * sharpe;
}
