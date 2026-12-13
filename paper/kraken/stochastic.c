#include <math.h>

double stochastic_oscillator(double close, double low, double high) {
    if (high == low) return 50.0;
    return 100.0 * (close - low) / (high - low);
}
