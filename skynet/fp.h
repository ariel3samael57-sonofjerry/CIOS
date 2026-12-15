#ifndef SKYNET_FP_H
#define SKYNET_FP_H
#include <stdint.h>
static inline int32_t fp_add(int32_t a, int32_t b, int *ov) {
    int64_t r = (int64_t)a + b;
    *ov = (r > INT32_MAX || r < INT32_MIN);
    return (int32_t)r;
}
#endif
