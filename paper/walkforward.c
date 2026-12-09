#include <stdint.h>

size_t regime_aware_window(size_t base, int regime) {
    if (regime > 0) return base * 2;
    if (regime < 0) return base / 2;
    return base;
}

int walkforward_anchored_vs_rolling(int window) {
    int anchored = window * 2;
    int rolling = window;
    return walkforward_compare(anchored, rolling);
}
