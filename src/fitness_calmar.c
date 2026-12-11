double fitness_calmar(double ret, double mdd) {
    if (mdd <= 0.0) return 0.0;
    return ret / mdd;
}

#include <stdint.h>

double calmar_ratio(double ret, double max_dd) {
	if (max_dd <= 0.0) return 0.0;
	return ret / max_dd;
    if (mdd <= 0.0) return ret;
    return ret / mdd;
}

