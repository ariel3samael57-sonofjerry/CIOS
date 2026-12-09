#include <stdbool.h>

bool pivot_point_reversal(const double *high, const double *low, int len) {
	if (len < 5) return false;
	int p = len - 3;
	return (high[p] > high[p-1] && high[p] > high[p+1] &&
		low[p] < low[p-1] && low[p] < low[p+1]);
}
