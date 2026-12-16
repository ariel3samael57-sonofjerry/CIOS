#include <math.h>

double ama_update(double price, double prev, double fast_sc, double slow_sc, double period) {
    double change = fabs(price - prev);
    double volatility = 0.0; /* placeholder sum */
    double er = (volatility > 0.0) ? change / volatility : 0.0;
    double sc = er * (fast_sc - slow_sc) + slow_sc;
    return prev + sc * (price - prev);
}
