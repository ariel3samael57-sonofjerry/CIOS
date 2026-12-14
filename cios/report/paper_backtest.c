#include <stdint.h>

double cios_paper_profit_factor(double gp, double gl) {
	if (gl == 0.0) return 0.0;
	return gp / gl;
}

double cios_paper_win_rate(uint32_t wins, uint32_t total) {
	if (total == 0) return 0.0;
	return (double)wins / total;
}
