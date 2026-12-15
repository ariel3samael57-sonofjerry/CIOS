#ifndef SEAL_FIXEDPOINT_H
#define SEAL_FIXEDPOINT_H

#include <stdint.h>

typedef enum { UNIT_NONE=0, UNIT_M=1, UNIT_S=2, UNIT_KG=3 } unit_t;

typedef struct {
    int64_t value;
    unit_t unit;
} fixed_t;

fixed_t fixed_make(int64_t v, unit_t u);

#endif
