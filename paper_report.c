#include <stdint.h>

double expectancy(double wr, double aw, double al) {
	return wr * aw - (1.0 - wr) * al;
}

double profit_factor(double gp, double gl) {
	return gl > 0.0 ? gp / gl : 0.0;
}
