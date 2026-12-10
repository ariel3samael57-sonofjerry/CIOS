#include <stdbool.h>

bool macd_histogram_filter(double macd, double signal, double threshold) {
    double hist = macd - signal;
    return (hist > threshold) || (hist < -threshold);
}
