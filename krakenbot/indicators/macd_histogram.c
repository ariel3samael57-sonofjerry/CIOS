#include "indicators.h"

double macd_histogram(double macd_line, double signal_line) {
    return macd_line - signal_line;
}

int macd_histogram_signal(double hist, double threshold) {
    if (hist > threshold) return 1;
    if (hist < -threshold) return -1;
    return 0;
}
