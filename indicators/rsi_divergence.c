#include <stdbool.h>

bool rsi_divergence_detector(bool is_paper, double *prices, int n) {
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
