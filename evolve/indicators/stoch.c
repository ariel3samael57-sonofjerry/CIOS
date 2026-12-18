#include <stdint.h>

double stoch_oscillator(double high, double low, double close) {
    if (high == low) return 50.0;
    double k = ((close - low) / (high - low)) * 100.0;
    if (k < 0.0) k = 0.0;
    if (k > 100.0) k = 100.0;
    return k;
}
