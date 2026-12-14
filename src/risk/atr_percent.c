#include <stdint.h>

double average_true_range_percent(double atr, double close) {
	if (close <= 0.0) return 0.0;
	return (atr / close) * 100.0;
}
