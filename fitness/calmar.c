#include <math.h>
#include "fitness.h"
double calmar_ratio(double ret, double mdd) {
  if (mdd <= 0.0) return 0.0;
  return ret / mdd;
}
void add_calmar_weight(struct weights *w) {
  w->calmar = 0.25;
}

double paper_fitness_calmar(double ret, double max_dd) {
    if (max_dd <= 0.0) return 0.0;
    return ret / max_dd;
}

double calmar_ratio(double returns[], double drawdowns[], size_t n) {
}

double calmar_ratio(double ret, double max_dd) {
	if (max_dd <= 0.0) return 0.0;
	return ret / max_dd;
    if (n == 0) return 0.0;
    double sum = 0.0;
    double max_dd = 0.0;
    for (size_t i = 0; i < n; ++i) {
        sum += returns[i];
        if (drawdowns[i] > max_dd) max_dd = drawdowns[i];
    }
    double avg_ret = sum / n;
    return (max_dd > 0.0) ? (avg_ret / max_dd) : 0.0;
}
double calmar_ratio(double ann_ret, double max_dd) {
    if (max_dd <= 0.0) return 0.0;
    return ann_ret / max_dd;
}
