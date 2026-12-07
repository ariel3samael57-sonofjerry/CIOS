#include "indicators.h"

double macd_histogram(double macd, double signal) {
    return macd - signal;
}

int macd_filter(double hist, double thresh) {
    return hist > thresh;
}
