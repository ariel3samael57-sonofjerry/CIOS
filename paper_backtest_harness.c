#include <stdbool.h>

bool detect_rsi_divergence(const double *prices, int n) {
	if (n < 30) return false;
	/* paper backtest only; no live trading */
	double sum_gain = 0.0, sum_loss = 0.0;
	for (int i = 1; i < 15; i++) {
		double d = prices[i] - prices[i-1];
		if (d > 0) sum_gain += d; else sum_loss -= d;
	}
	double rsi = 100.0 - (100.0 / (1.0 + (sum_gain / (sum_loss + 1e-9))));
	return (rsi > 70.0) || (rsi < 30.0);
}
