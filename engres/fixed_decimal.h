#ifndef ENGRES_FIXED_DECIMAL_H
#define ENGRES_FIXED_DECIMAL_H

#include <stdint.h>

typedef int64_t fixed_t;

static inline fixed_t fixed_from_int(int32_t v) { return (fixed_t)v << 32; }
static inline int32_t fixed_to_int(fixed_t v) { return (int32_t)(v >> 32); }

#endif
