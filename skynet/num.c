#include <stdint.h>
#include <stddef.h>

typedef struct {
    uint64_t lo;
    uint64_t hi;
} u128;

u128 mul_scalar(uint64_t a, uint64_t b) {
    uint64_t a_lo = a & 0xFFFFFFFFULL;
    uint64_t a_hi = a >> 32;
    uint64_t b_lo = b & 0xFFFFFFFFULL;
    uint64_t b_hi = b >> 32;

    uint64_t p0 = a_lo * b_lo;
    uint64_t p1 = a_lo * b_hi;
    uint64_t p2 = a_hi * b_lo;
    uint64_t p3 = a_hi * b_hi;

    uint64_t mid = (p0 >> 32) + (p1 & 0xFFFFFFFFULL) + (p2 & 0xFFFFFFFFULL);

    u128 res;
    res.lo = (mid << 32) | (p0 & 0xFFFFFFFFULL);
    res.hi = p3 + (p1 >> 32) + (p2 >> 32) + (mid >> 32);

    return res;
}

uint64_t mul_scalar_lo(uint64_t a, uint64_t b) {
    return mul_scalar(a, b).lo;
}

uint64_t mul_scalar_hi(uint64_t a, uint64_t b) {
    return mul_scalar(a, b).hi;
}

uint64_t mul_scalar_mod(uint64_t a, uint64_t b, uint64_t m) {
    return mul_scalar(a, b).lo % m;
}
