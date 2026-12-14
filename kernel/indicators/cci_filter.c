#include <stdbool.h>

bool cci_mean_reversion(double tp, double sma, double md, double thresh) {
    if (md <= 0.0) return false;
    double cci = (tp - sma) / (0.015 * md);
    return (cci < -thresh) || (cci > thresh);
}
