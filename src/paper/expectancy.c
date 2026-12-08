#include <stdint.h>

double paper_expectancy(double wr, double aw, double al) {
	return wr * aw - (1.0 - wr) * al;
}
