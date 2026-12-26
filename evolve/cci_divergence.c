#include <math.h>

int cci_divergence(double price, double cci_prev, double cci) {
    if (price > 0.0 && cci_prev < -100.0 && cci > 100.0) return 1;
    if (price < 0.0 && cci_prev > 100.0 && cci < -100.0) return -1;
    return 0;
}
