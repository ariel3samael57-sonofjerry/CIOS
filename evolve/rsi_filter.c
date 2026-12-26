#include <stdbool.h>

bool paper_rsi_mean_reversion(double rsi) {
	if (rsi > 70.0 || rsi < 30.0)
		return true;
	return false;
}
