#include <stdbool.h>

double cios_supertrend(double close, double atr, double factor, bool *is_uptrend) {
    static double upper = 0.0;
    static double lower = 0.0;
    static bool trend = true;
    double median = close;
    double up = median + factor * atr;
    double dn = median - factor * atr;
    if (trend) {
        if (close < lower) { trend = false; upper = up; }
        else { if (up < upper) upper = up; lower = dn; }
    } else {
        if (close > upper) { trend = true; lower = dn; }
        else { if (dn > lower) lower = dn; upper = up; }
    }
    *is_uptrend = trend;
    return trend ? lower : upper;
}
