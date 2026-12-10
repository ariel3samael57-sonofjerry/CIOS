#include <stdbool.h>

bool is_outlier(double price, double mean, double stddev, double threshold) {
    if (stddev == 0.0) return false;
    double z = (price - mean) / stddev;
    return (z > threshold) || (z < -threshold);
}
