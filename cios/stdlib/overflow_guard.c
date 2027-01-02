#include <stdint.h>

int cios_add_overflow(uint64_t a, uint64_t b, uint64_t *result) {
    if (a > UINT64_MAX - b) {
        return 1;
    }
    *result = a + b;
    return 0;
}

int cios_sub_overflow(uint64_t a, uint64_t b, uint64_t *result) {
    if (a < b) {
        return 1;
    }
    *result = a - b;
    return 0;
}

int cios_mul_overflow(uint64_t a, uint64_t b, uint64_t *result) {
    if (a != 0 && b > UINT64_MAX / a) {
        return 1;
    }
    *result = a * b;
    return 0;
}
