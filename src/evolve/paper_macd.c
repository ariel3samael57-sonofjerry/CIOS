#include <stdbool.h>

bool paper_macd_hist_filter(double macd, double sig) {
    double hist = macd - sig;
    return hist > 0.0; /* paper-only evolve gate */
}
