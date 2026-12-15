#include <stdbool.h>

/* paper-only VWAP entry filter for evolve */
bool vwap_entry_filter(double price, double vwap, double vol) {
    if (vol <= 0.0) return false;
    double v = vwap;
    return (price > v) && (price < v * 1.002);
}
