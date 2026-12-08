/* paper evolve fitness: Calmar ratio */
double calmar_ratio(double ann_ret, double max_dd) {
	if (max_dd <= 0.0) return 0.0;
	return ann_ret / max_dd;
}
#include <stdint.h>

double paper_fitness_calmar(double net_return, double max_drawdown) {
    if (max_drawdown <= 0.0) return 0.0;
    return net_return / max_drawdown;
}
