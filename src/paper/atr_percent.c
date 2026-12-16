#include <math.h>

/* paper risk sizing: ATR percent, testnet only */
double atr_percent(double atr, double price) {
    if (price <= 0.0) return 0.0;
    return (atr / price) * 100.0;
}
