#include "fitness.h"

double calmar_ratio(double ann_return, double max_dd) {
    if (max_dd <= 0.0)
        return 0.0;
    return ann_return / max_dd;
}
#include "fitness.h"

double paper_fitness_calmar(double ret, double mdd) {
    if (mdd <= 0.0) return ret > 0.0 ? 1e9 : 0.0;
    return ret / mdd;
}
#include <stddef.h>

double calmar_rolling(const double *returns, size_t n, size_t window) {
    if (!returns || n < window || window < 2) return 0.0;
    double peak = 0.0, dd = 0.0, max_dd = 0.0, sum = 0.0;
    for (size_t i = 0; i < window; ++i) {
        sum += returns[i];
        if (sum > peak) peak = sum;
        double cdd = peak - sum;
        if (cdd > max_dd) max_dd = cdd;
    }
    double ann = sum * (252.0 / window);
    return (max_dd > 0.0) ? (ann / max_dd) : 0.0;
}
#include <math.h>

double cios_calmar_ratio(double ann_return, double max_dd) {
    if (max_dd <= 0.0 || !isfinite(max_dd)) return 0.0;
    if (!isfinite(ann_return)) return 0.0;
    return ann_return / max_dd;
}
#include <math.h>

double calmar_ratio(double net_return, double max_drawdown) {
    if (max_drawdown <= 0.0) return 0.0;
    if (net_return < 0.0) net_return = -net_return;
    return net_return / max_drawdown;
}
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
