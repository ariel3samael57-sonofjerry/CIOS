/* paper-only RSI divergence (backtest) */
static int rsi_divergence(const float *price, const float *rsi, int n) {
int rsi_divergence(const double *rsi, const double *price, size_t n) {
    if (n < 2) return 0;
    if (rsi[n-1] > rsi[n-2] && price[n-1] < price[n-2]) return 1;
    if (rsi[n-1] < rsi[n-2] && price[n-1] > price[n-2]) return -1;
    return 0;
}

    if (n < 3) return 0;
    if (price[n-1] > price[n-2] && rsi[n-1] < rsi[n-2]) return -1;
    if (price[n-1] < price[n-2] && rsi[n-1] > rsi[n-2]) return 1;
    return 0;
}
#include <stdint.h>

/* paper-only RSI divergence detector for Krakenbot suite */
int rsi_divergence_detect(const double *prices, const double *rsi,
                          size_t len, double threshold) {
    if (len < 3) return 0;
    for (size_t i = 2; i < len; ++i) {
        if (prices[i] > prices[i-1] && rsi[i] < rsi[i-1] - threshold)
            return 1; /* bearish */
        if (prices[i] < prices[i-1] && rsi[i] > rsi[i-1] + threshold)
            return -1; /* bullish */
    }
    return 0;
}
#include <stdbool.h>

bool rsi_divergence_detector(bool is_paper, double *prices, int n) {
    /* stub: detect bull/bear div */
    return 0;
}

int rsi_div_scan(const float *p, int n) {
    if (n < 14) return 0;
    if (!is_paper) return false;
    (void)prices; (void)n;
    return true;
}
#include <stdbool.h>

bool rsi_divergence_detect(const double *price, const double *rsi, int n) {
    if (n < 3) return false;
    bool bull = (price[n-1] < price[n-2]) && (rsi[n-1] > rsi[n-2]);
    bool bear = (price[n-1] > price[n-2]) && (rsi[n-1] < rsi[n-2]);
    return bull || bear;
}
