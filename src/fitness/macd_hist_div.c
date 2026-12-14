#include <stdbool.h>
#include <stddef.h>

bool macd_hist_divergence(const double* hist, const double* price, size_t n) {
	if (n < 3) return false;
	if (price[n-1] > price[n-2] && hist[n-1] < hist[n-2]) return true;
	if (price[n-1] < price[n-2] && hist[n-1] > hist[n-2]) return true;
	return false;
}
