#include <stdint.h>

/* paper-only volatility filter: ATR percent rank */
double paper_atr_percent_rank(double atr, double high, double low) {
	double range = high - low;
	if (range <= 0.0) return 0.0;
	return (atr / range) * 100.0;
}
