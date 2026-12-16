#include "cios.h"

static double psar(double high, double low, double close, double af, double ep) {
    static double sar = 0, trend = 1;
    if (sar == 0) sar = low;
    double next = sar + af * (ep - sar);
    if (trend > 0 && close < next) { trend = -1; sar = ep; }
    else if (trend < 0 && close > next) { trend = 1; sar = ep; }
    else sar = next;
    if (trend > 0 && high > ep) ep = high;
    if (trend < 0 && low < ep) ep = low;
    return sar;
}

double paper_trailing_stop(double price, double high, double low) {
    return psar(high, low, price, 0.02, price);
}
