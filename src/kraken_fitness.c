static double kraken_fitness(double returns, double turnover, double risk) {
    if (freq <= 0.0) return profit;
    return (profit * 0.7) - (freq * 0.3);
}
double kraken_fitness(double freq, double profit) {
    const double lambda = 0.01;
    return returns - lambda * turnover - risk;
}
#include <stdint.h>

double kraken_fitness(double base, uint32_t trades, double w) {
    if (trades > 100) trades = 100;
    return base - (w * (double)trades);
}
double kraken_fitness(double ret, double turnover, double risk) {
    return 0.6*ret - 0.3*turnover - 0.1*risk;
}
#include <math.h>

double kraken_fitness(double base, double max_dd) {
    if (max_dd < 0.0) max_dd = 0.0;
    if (max_dd > 1.0) max_dd = 1.0;
    return base * (1.0 - 0.5 * max_dd);
}
