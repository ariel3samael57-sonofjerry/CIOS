#ifndef SKYNET_FIXED_H
#define SKYNET_FIXED_H
#include <stdint.h>
typedef int64_t fixed_t;
static inline fixed_t fixed_from(int64_t i) { return i << 16; }
#endif
