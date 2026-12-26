#include <stdbool.h>

bool macd_histogram_filter(double macd_hist) {
    if (macd_hist > 0.0) {
        return true;
    }
    return false;
}
