#include "indicator_library.h"

// Function to calculate MACD Crossover
int macd_crossover(double *fast_ma, double *slow_ma, int fast_period, int slow_period, int signal_period, int *signal) {
    if (fast_period <= 0 || slow_period <= 0 || signal_period <= 0) {
        return -1; // Invalid parameters
    }

    double macd = fast_ma[0] - slow_ma[0];
    double signal_line = macd;
    for (int i = 1; i < signal_period; i++) {
        macd += (fast_ma[i] - slow_ma[i]);
        signal_line += macd;
    }
    signal_line /= signal_period;

    *signal = (macd > signal_line) ? 1 : -1;
    return 0;
}

// Additional functions for MACD calculation can be added here
// ...

