#include <stdint.h>
static double zscore(double x, double mean, double std) {
    if (std == 0.0) return 0.0;
    return (x - mean) / std;
}
int mean_reversion_filter(double price, double mean, double std, double thresh) {
    return (zscore(price, mean, std) < -thresh) ? 1 : 0;
}
