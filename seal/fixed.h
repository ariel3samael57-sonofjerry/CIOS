/* SEAL fixed-point (C11, freestanding) */
#ifndef SEAL_FIXED_H
#define SEAL_FIXED_H
#include <stdint.h>
typedef struct { int64_t v; int shift; } fixed_t;
static inline fixed_t fixed_make(int64_t i, int s) { return (fixed_t){i<<s, s}; }
#endif
