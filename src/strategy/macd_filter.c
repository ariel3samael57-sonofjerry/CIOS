#include <stdbool.h>
bool macd_crossover_filter(double macd, double signal) {
    static double prev_macd = 0.0;
    bool cross = (prev_macd <= signal) && (macd > signal);
    prev_macd = macd;
    return cross;
}
