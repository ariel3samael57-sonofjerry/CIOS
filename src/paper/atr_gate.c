#include <stdbool.h>

bool atr_percent_gate(double atr, double close, double max_pct) {
    if (close <= 0.0) return false;
    double pct = (atr / close) * 100.0;
    return pct <= max_pct;
}
