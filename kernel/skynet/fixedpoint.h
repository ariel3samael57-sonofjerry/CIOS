/* Freestanding fixed-point 64-bit arithmetic (Q32.32) */
#ifndef SKYNET_FIXEDPOINT_H
#define SKYNET_FIXEDPOINT_H

typedef unsigned long long uint64_t;
typedef long long int64_t;
typedef unsigned __int128 uint128_t;
typedef __int128 int128_t;

#define FP_SCALE_BITS 32
#define FP_ONE (((int64_t)1) << FP_SCALE_BITS)

static inline int64_t fp_from_int(int64_t x) {
    return x << FP_SCALE_BITS;
}

static inline int64_t fp_to_int(int64_t x) {
    return x >> FP_SCALE_BITS;
}

static inline int64_t fp_add(int64_t a, int64_t b) {
    return a + b;
}

static inline int64_t fp_sub(int64_t a, int64_t b) {
    return a - b;
}

static inline int64_t fp_mul(int64_t a, int64_t b) {
    int128_t prod = (int128_t)a * (int128_t)b;
    return (int64_t)(prod >> FP_SCALE_BITS);
}

static inline int64_t fp_div(int64_t a, int64_t b) {
    if (b == 0) {
        return 0;
    }
    int128_t num = ((int128_t)a) << FP_SCALE_BITS;
    return (int64_t)(num / b);
}

static inline int64_t fp_abs(int64_t a) {
    return (a < 0) ? -a : a;
}

static inline int64_t fp_clamp(int64_t val, int64_t min_val, int64_t max_val) {
    if (val < min_val) return min_val;
    if (val > max_val) return max_val;
    return val;
}

#endif /* SKYNET_FIXEDPOINT_H */
