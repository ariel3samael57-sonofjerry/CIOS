#include <stdbool.h>

bool regime_ichimoku_filter(double price, double span_a, double span_b) {
    double cloud_top = span_a > span_b ? span_a : span_b;
    return price > cloud_top;
}
static int rsi_div_filter(double rsi, double price_change) {
	if (rsi > 70.0 && price_change < 0.0) return 0;
/* paper-only RSI divergence filter for krakenbot regime */
bool rsi_divergence_filter(double rsi, double price_delta) {
    if (rsi > 70.0 && price_delta < 0.0) return true;
    if (rsi < 30.0 && price_delta > 0.0) return true;
    return false;
}

	if (rsi < 30.0 && price_change > 0.0) return 0;
	return 1;
}
