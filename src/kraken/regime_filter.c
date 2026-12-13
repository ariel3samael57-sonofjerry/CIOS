#include <math.h>
static double ema(double x, double prev, double alpha) {
    return alpha * x + (1 - alpha) * prev;
}
int regime_filter(double price, double *fast, double *slow, double af, double as) {
    *fast = ema(price, *fast, af);
    *slow = ema(price, *slow, as);
    return *fast > *slow ? 1 : 0;
}
