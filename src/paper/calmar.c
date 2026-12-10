double cios_calmar(double cagr, double max_dd) {
	if (max_dd <= 0.0) return 0.0;
	return cagr / max_dd;
}
#include <math.h>
double cios_calmar(double ret, double mdd) {
    if (mdd <= 0.0) return 0.0;
    return ret / mdd;
}
