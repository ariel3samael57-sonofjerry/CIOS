double cios_calmar(double ret, double mdd) {
    if (mdd <= 0.0) return 0.0;
    return ret / mdd;
}
double calmar_ratio(double ann_ret, double max_dd) {
	if (max_dd <= 0.0) return 0.0;
	return ann_ret / max_dd;
}

#include "fitness.h"

double calmar_ratio(double ret, double mdd) {
    if (mdd <= 0.0) return 0.0;
    return ret / mdd;
}
