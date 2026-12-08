#include <stdint.h>

int regime_macd_hist_filter(int64_t hist) {
    if (hist > 0) return 1; /* bull */
    if (hist < 0) return -1; /* bear */
    return 0;
}
