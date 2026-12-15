#include <stdint.h>

double paper_expectancy(double wr, double aw, double al) {
    if (wr < 0.0 || wr > 1.0) return 0.0;
    return wr * aw - (1.0 - wr) * al;
}

double paper_expectancy(double wr, double aw, double al) {
	return wr * aw - (1.0 - wr) * al;
}
