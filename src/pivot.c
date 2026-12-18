#include <stdint.h>

static inline int64_t pivot_point(int64_t h, int64_t l, int64_t c) {
    return (h + l + c) / 3;
}

static inline int64_t support1(int64_t p, int64_t h) {
    return 2 * p - h;
}

static inline int64_t resistance1(int64_t p, int64_t l) {
    return 2 * p - l;
}
double cios_pivot_point(double high, double low, double close) {
    return (high + low + close) / 3.0;
}

double cios_pivot_r1(double pivot, double high) {
    return 2.0 * pivot - high;
}
double pivot_point(double high, double low, double close) {
double cios_pivot(double h, double l, double c) {
    return (h + l + c) / 3.0;
}

/* paper-only pivot calculator */
    return (high + low + close) / 3.0;
}

double r1(double pivot, double high) {
    return 2.0 * pivot - high;
}
#include <stdint.h>

double cios_pivot_point(double high, double low, double close) {
    return (high + low + close) / 3.0;
}
