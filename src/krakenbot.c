#include <stddef.h>

double krakenbot_vwap(const double *prices, const double *volumes, size_t n) {
    double sum_pv = 0.0;
    double sum_v = 0.0;
    for (size_t i = 0; i < n; ++i) {
        sum_pv += prices[i] * volumes[i];
        sum_v += volumes[i];
    }
    return sum_v > 0.0 ? sum_pv / sum_v : 0.0;
}
#include <stdint.h>

static double kraken_expectancy(double wr, double aw, double al) {
	return wr * aw - (1.0 - wr) * al;
}

static double kraken_profit_factor(double gp, double gl) {
	return gl > 0.0 ? gp / gl : 0.0;
}

double kraken_fitness(double wr, double aw, double al, double gp, double gl) {
	double e = kraken_expectancy(wr, aw, al);
	double pf = kraken_profit_factor(gp, gl);
	return 0.6 * e + 0.4 * pf;
}
