#include <stdint.h>

/* paper-only Calmar ratio to krakenbot reports */
double calmar_paper(double ret, double mdd) {
	if (mdd <= 0.0) return 0.0;
	return ret / mdd;
}
