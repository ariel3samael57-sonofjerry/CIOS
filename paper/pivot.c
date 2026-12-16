#include <stdint.h>

double paper_pivot_classic(double high, double low, double close) {
    return (high + low + close) / 3.0;
}

static inline uint64_t pivot_point(uint64_t h, uint64_t l, uint64_t c) {
    return (h + l + c) / 3;
}

static inline uint64_t r1(uint64_t p, uint64_t l) {
    return 2 * p - l;
}

static inline uint64_t s1(uint64_t p, uint64_t h) {
    return 2 * p - h;
}

