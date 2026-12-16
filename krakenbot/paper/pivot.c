#include <stdint.h>

double pivot_point(double high, double low, double close) {
    return (high + low + close) / 3.0;
}
