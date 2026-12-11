#include <stdint.h>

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
