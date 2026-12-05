#include <math.h>

static double calmar_to_sortino(double calmar, double sortino) {
	if (sortino == 0.0) return 0.0;
	return calmar / sortino;
}
