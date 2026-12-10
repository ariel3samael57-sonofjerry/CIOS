static int macd_hist_slope_ok(double h[], int n) {
    if (n < 3) return 0;
    return (h[n-1] > h[n-2]) ? 1 : 0;
}
#include <stdbool.h>
static int macd_hist_filter(double macd, double sig) {
    /* paper-only, no live */
    double h = macd - sig;
    return h > 0.0;
}


bool macd_crossover_filter(double macd, double signal) {
    static double prev_macd = 0.0;
    static double prev_signal = 0.0;
    bool cross = (prev_macd <= prev_signal) && (macd > signal);
    prev_macd = macd;
    prev_signal = signal;
    return cross;
}
