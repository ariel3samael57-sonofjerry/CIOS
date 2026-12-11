#include <stdbool.h>

bool kraken_pivot_breakout(double high, double low, double close, double pivot) {
    if (close > pivot && high > pivot) return true;
    if (close < pivot && low < pivot) return true;
    return false;
}
