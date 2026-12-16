#include <stdint.h>
static int32_t macd_hist(int32_t fast, int32_t slow, int32_t signal) {
    int32_t macd = fast - slow;
    int32_t hist = macd - signal;
    return (hist > 0) ? 1 : ((hist < 0) ? -1 : 0);
}

double cios_macd_hist(double macd_line, double signal_line) {
    return macd_line - signal_line;
}
