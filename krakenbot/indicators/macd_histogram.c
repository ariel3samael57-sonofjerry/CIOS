#include "indicators.h"

bool macd_hist_crossover(const double *hist, int len) {
    if (len < 2) return false;
    double prev = hist[len-2];
    double curr = hist[len-1];
    return (prev <= 0.0 && curr > 0.0) || (prev >= 0.0 && curr < 0.0);
}

double macd_histogram(double macd_line, double signal_line) {
    return macd_line - signal_line;
}

int macd_histogram_signal(double hist, double threshold) {
    if (hist > threshold) return 1;
    if (hist < -threshold) return -1;
    return 0;
}
