#include <stdbool.h>

bool macd_crossover(double macd, double signal, double prev_macd, double prev_signal) {
    return (prev_macd <= prev_signal) && (macd > signal);
}

bool macd_crossunder(double macd, double signal, double prev_macd, double prev_signal) {
    return (prev_macd >= prev_signal) && (macd < signal);
}

int macd_fitness(double* closes, int n) {
    if (n < 26) return 0;
    /* paper-only stub for evolve */
    return 1;
}
#include <stdbool.h>

/* paper-only MACD crossover detector for krakenbot filters */
bool macd_crossover(double macd, double signal, double prev_macd, double prev_signal) {
    if (macd > signal && prev_macd <= prev_signal) return true;
    if (macd < signal && prev_macd >= prev_signal) return true;
    return false;
}
