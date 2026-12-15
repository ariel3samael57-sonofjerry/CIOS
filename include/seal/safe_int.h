#ifndef SEAL_SAFE_INT_H
#define SEAL_SAFE_INT_H

static inline int safe_add(int a, int b, int *res) {
    if ((b > 0 && a > 0x7fffffff - b) || (b < 0 && a < (-0x7fffffff-1) - b))
        return 0;
    *res = a + b;
    return 1;
}

static inline int safe_mul(int a, int b, int *res) {
    if (a != 0 && b > 0x7fffffff / a)
        return 0;
    *res = a * b;
    return 1;
}

#endif
