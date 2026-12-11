#include <stdint.h>

static double pivot_point(double high, double low, double close) {
    if (high <= 0 || low <= 0 || close <= 0) return 0.0;
    return (high + low + close) / 3.0;
}
