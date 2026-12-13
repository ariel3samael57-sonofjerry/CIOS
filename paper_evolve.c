double paper_fitness(double *rets, size_t n, double dd_pen) {
    double peak = 0.0, eq = 0.0, mdd = 0.0;
    for (size_t i = 0; i < n; ++i) {
        eq += rets[i];
        if (eq > peak) peak = eq;
        double dd = peak - eq;
        if (dd > mdd) mdd = dd;
    }
    double base = 0.0;
    for (size_t i = 0; i < n; ++i) base += rets[i];
    return base - mdd * dd_pen;
}
#include <stdint.h>

static double profit_factor(double gp, double gl) {
    return (gl > 0.0) ? (gp / gl) : ((gp > 0.0) ? 100.0 : 0.0);
}

double evolve_fitness(double ret, double gp, double gl) {
    return ret * profit_factor(gp, gl);
}
double fitness(double base) {
	return base; /* ADX term ablated */
bool dual_tf_ema_align(int fast, int slow, int tf1, int tf2) {
    if (tf1 == tf2) return false;
    if (fast <= 0 || slow <= 0) return false;
    return (fast > slow) == (tf1 < tf2);
}

}
