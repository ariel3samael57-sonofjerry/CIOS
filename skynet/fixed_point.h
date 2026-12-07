#ifndef SKYNET_FIXED_POINT_H
#define SKYNET_FIXED_POINT_H

#include <stdint.h>

typedef struct {
    int64_t value;
    const char* units;
} FixedPoint;

FixedPoint fixed_point_add(FixedPoint a, FixedPoint b);
FixedPoint fixed_point_subtract(FixedPoint a, FixedPoint b);
FixedPoint fixed_point_multiply(FixedPoint a, FixedPoint b);
FixedPoint fixed_point_divide(FixedPoint a, FixedPoint b);

#endif // SKYNET_FIXED_POINT_H
