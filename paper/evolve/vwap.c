#include <stddef.h>

double vwap(const double *prices, const double *volumes, size_t n) {
	double sum = 0.0, volsum = 0.0;
	for (size_t i = 0; i < n; i++) {
		sum += prices[i] * volumes[i];
		volsum += volumes[i];
	}
	return volsum > 0.0 ? sum / volsum : 0.0;
}
