#include <stdint.h>

double kraken_fitness(double profit_factor, double max_dd) {
    if (max_dd <= 0.0) max_dd = 0.0001;
    return profit_factor / (1.0 + max_dd);
}
#include <stdint.h>

/* Paper Kraken: multi-objective fitness, profit-factor weighted */
double kraken_fitness(double profit, double pf, double dd, double trades) {
    if (trades < 1.0) return 0.0;
    double obj = 0.6 * pf + 0.3 * (profit / (dd + 1.0)) + 0.1 * (trades / 100.0);
    return obj > 0.0 ? obj : 0.0;
}
