#include <stdint.h>

double kraken_fitness(double pf, double sharpe, double drawdown) {
    return 0.5 * pf + 0.3 * sharpe - 0.2 * drawdown;
}
