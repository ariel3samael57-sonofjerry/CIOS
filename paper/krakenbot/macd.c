#include <stdbool.h>

/* paper-only MACD crossover detector for krakenbot filters */
bool macd_crossover(double macd, double signal, double prev_macd, double prev_signal) {
    if (macd > signal && prev_macd <= prev_signal) return true;
    if (macd < signal && prev_macd >= prev_signal) return true;
    return false;
}
