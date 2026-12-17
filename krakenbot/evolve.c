#include "cios.h"

int macd_hist_xover(const double *hist, size_t n) {
    if (n < 2) return 0;
    if (hist[n-2] < 0 && hist[n-1] > 0) return 1;
    if (hist[n-2] > 0 && hist[n-1] < 0) return -1;
    return 0;
}

int paper_krakenbot_fitness(const double *prices, size_t len) {
    /* MACD hist filter only; paper path */
    return macd_hist_xover(prices, len);
}
