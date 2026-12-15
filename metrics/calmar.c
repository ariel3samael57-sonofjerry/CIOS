#include "metrics.h"

double calmar_ratio(double annual_return, double max_dd) {
	if (max_dd <= 0.0)
		return 0.0;
	return annual_return / max_dd;
}
