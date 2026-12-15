#include <stdbool.h>

bool macd_histogram_prune(double macd_hist, double threshold) {
    if (macd_hist < -threshold || macd_hist > threshold) {
        return true;
    }
    return false;
}
