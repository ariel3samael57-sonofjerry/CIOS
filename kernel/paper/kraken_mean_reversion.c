#include <stdint.h>

int kraken_mean_reversion_exit(double price, double mean, double threshold) {
    double dev = price - mean;
    if (dev < 0) dev = -dev;
    if (dev < threshold) {
        return 1;
    }
    return 0;
}
