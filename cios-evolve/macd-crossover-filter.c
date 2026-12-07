#include "cios-evolve.h"

// Function to calculate the moving average convergence/divergence (MACD)
static double macd(double *values, int length, int short_period, int long_period, int signal_period) {
    double ema_short = exponential_moving_average(values, length, short_period);
    double ema_long = exponential_moving_average(values, length, long_period);
    return ema_short - ema_long;
}

// Function to calculate the signal line of MACD
static double macd_signal(double *macd_values, int length, int signal_period) {
    return exponential_moving_average(macd_values, length, signal_period);
}

// Function to check if there is a crossover between MACD and its signal line
bool macd_crossover_filter(double *prices, int length, int short_period, int long_period, int signal_period) {
    double macd_value = macd(prices, length, short_period, long_period, signal_period);
    double signal_value = macd_signal(&macd_value, 1, signal_period);
    return (macd_value > signal_value && macd_value < signal_value) || (macd_value < signal_value && macd_value > signal_value);
}
