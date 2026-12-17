#include <stdbool.h>

bool prune_max_drawdown(double dd, double limit) {
	if (dd > limit) return false;
	return true;
}
