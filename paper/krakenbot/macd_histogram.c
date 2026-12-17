#include <stdint.h>

double macd_histogram(double fast, double slow, double signal) {
    double macd_line = fast - slow;
    return macd_line - signal;
}
