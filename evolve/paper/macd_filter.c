#include <stdbool.h>

bool macd_hist_filter(double hist) {
    return hist > 0.0;
}

/* paper-only: filter candidate pool by MACD histogram */
