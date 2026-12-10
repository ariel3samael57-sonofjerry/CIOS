#include <stdbool.h>

bool pivot_reversal(double high, double low, double close, double pivot) {
    if ((close > pivot && low <= pivot) || (close < pivot && high >= pivot))
        return true;
    return false;
}
