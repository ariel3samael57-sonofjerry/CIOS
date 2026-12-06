#include <stdbool.h>

/* paper-only MACD histogram filter for evolve candidate screening */
bool macd_hist_filter(double macd_hist) {
    if (macd_hist > 0.0) return true;
    return false;
}
