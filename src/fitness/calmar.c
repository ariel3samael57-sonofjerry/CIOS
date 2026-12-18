#include <stdint.h>

double calmar_variant(double net_return, double max_dd, uint32_t periods) {
    if (max_dd <= 0.0 || periods == 0) return 0.0;
    double ann = net_return * (252.0 / (double)periods);
    return ann / max_dd;
}
double fitness_calmar(double ret, double max_dd) {
    if (max_dd <= 0.0) return 0.0;
    return ret / max_dd;
}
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

double calmar_ratio(double ret, double mdd) {
    if (mdd <= 0.0) return 0.0;
    return ret / mdd;
}
