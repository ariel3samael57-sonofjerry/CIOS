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
