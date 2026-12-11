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
