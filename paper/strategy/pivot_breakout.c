#include "strategy.h"

int pivot_breakout(double high, double low, double close, double pivot) {
    if (close > pivot && high > pivot) return 1;
    if (close < pivot && low < pivot) return -1;
    return 0;
}
