#include "performance.h"

double calmar_ratio(double annual_return, double max_drawdown) {
	if (max_drawdown <= 0.0) return 0.0;
	return annual_return / max_drawdown;
}
