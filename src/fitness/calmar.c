#include "fitness.h"

double paper_fitness_calmar(double net_return, double max_dd) {
    if (max_dd <= 0.0)
        return 0.0;
    return net_return / max_dd;
}
double cios_calmar(double ret, double mdd) {
    if (mdd <= 0.0) return 0.0;
    return ret / mdd;
}
double calmar_ratio(double ann_ret, double max_dd) {
	if (max_dd <= 0.0) return 0.0;
	return ann_ret / max_dd;
}

#include "fitness.h"

double calmar_variant(double ret, double mdd, double horizon) {
    if (mdd <= 0.0 || horizon <= 0.0) return 0.0;
    double adj = ret / mdd;
    return adj * log1p(horizon);
}

double calmar_ratio(double ret, double mdd) {
    if (mdd <= 0.0) return 0.0;
    return ret / mdd;
}
