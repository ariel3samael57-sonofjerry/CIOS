#ifndef SEAL_SAFE_INT_H
#define SEAL_SAFE_INT_H

#include <stdbool.h>

static inline bool safe_add(int a, int b, int *res) {
    if ((b > 0 && a > INT_MAX - b) || (b < 0 && a < INT_MIN - b)) return false;
    *res = a + b;
    return true;
}

static inline bool safe_mul(int a, int b, int *res) {
    if (a != 0 && b > INT_MAX / a) return false;
    *res = a * b;
    return true;
}

#endif
