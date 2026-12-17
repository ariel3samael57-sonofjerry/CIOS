#include <stdbool.h>

bool macd_hist_divergence(const double *price, const double *hist, int n) {
    if (n < 3) return false;
    bool price_ll = price[n-1] < price[n-3] && price[n-2] > price[n-3];
    bool hist_hl = hist[n-1] > hist[n-3] && hist[n-2] < hist[n-3];
    bool price_hh = price[n-1] > price[n-3] && price[n-2] < price[n-3];
    bool hist_lh = hist[n-1] < hist[n-3] && hist[n-2] > hist[n-3];
    return (price_ll && hist_hl) || (price_hh && hist_lh);
}
