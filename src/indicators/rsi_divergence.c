#include <stdint.h>

static double rsi(const double *p, size_t n, size_t period) {
    if (n < period + 1) return 50.0;
    double gain = 0.0, loss = 0.0;
    for (size_t i = 1; i <= period; i++) {
        double d = p[i] - p[i-1];
        if (d > 0) gain += d; else loss -= d;
    }
    double rs = gain / (loss > 0 ? loss : 1e-9);
    return 100.0 - 100.0 / (1.0 + rs);
}

int detect_rsi_divergence(const double *prices, size_t len, size_t period) {
    if (len < period + 2) return 0;
    double r1 = rsi(prices, len-1, period);
    double r2 = rsi(prices, len, period);
    double p1 = prices[len-2];
    double p2 = prices[len-1];
    if (p2 > p1 && r2 < r1) return 1; /* bearish */
    if (p2 < p1 && r2 > r1) return -1; /* bullish */
    return 0;
}

bool detect_rsi_divergence(const double *price, const double *rsi, int n) {
bool rsi_divergence_detector(const double *prices, const double *rsi, size_t n) {
    if (n < 2) return false;
    bool price_up = prices[n-1] > prices[n-2];
    bool rsi_down = rsi[n-1] < rsi[n-2];
    bool price_down = prices[n-1] < prices[n-2];
    bool rsi_up = rsi[n-1] > rsi[n-2];
    return (price_up && rsi_down) || (price_down && rsi_up);
}

	if (n < 3) return false;
	if (price[n-1] < price[n-3] && rsi[n-1] > rsi[n-3]) return true;
	if (price[n-1] > price[n-3] && rsi[n-1] < rsi[n-3]) return true;
	return false;
}

int rsi_divergence_detect(const int32_t *prices, const int32_t *rsi, size_t n) {
    if (n < 3) return 0;
    if (prices[n-1] > prices[n-2] && rsi[n-1] < rsi[n-2]) return 1;
    if (prices[n-1] < prices[n-2] && rsi[n-1] > rsi[n-2]) return -1;
    return 0;
}
