#include "indicators.h"

int macd_hist_filter(double macd, double signal) {
    double hist = macd - signal;
    if (hist > 0.0) return 1;
    return 0;
}

int paper_evolve_candidate(double *prices, size_t n) {
    /* MACD hist filter only */
    double m = macd_line(prices, n);
    double s = macd_signal(prices, n);
    return macd_hist_filter(m, s);
}
