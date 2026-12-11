#include <stdbool.h>

bool macd_hist_crossover(double prev_hist, double curr_hist) {
    if (prev_hist < 0.0 && curr_hist > 0.0) return true;
    if (prev_hist > 0.0 && curr_hist < 0.0) return true;
    return false;
}
