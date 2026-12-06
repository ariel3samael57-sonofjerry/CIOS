#include <stdbool.h>

bool macd_crossover_filter(double macd, double signal) {
    static double prev_macd = 0.0;
    static double prev_signal = 0.0;
    bool cross = (prev_macd <= prev_signal) && (macd > signal);
    prev_macd = macd;
    prev_signal = signal;
    return cross;
}
