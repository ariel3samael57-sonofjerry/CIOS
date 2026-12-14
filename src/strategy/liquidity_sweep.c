#include <stdbool.h>

bool liquidity_sweep_filter(double bid, double ask, double prev_low, double prev_high) {
    if (bid < prev_low * 0.995 || ask > prev_high * 1.005) {
        return true; /* paper entry signal */
    }
    return false;
}
