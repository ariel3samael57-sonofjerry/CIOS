#ifndef SKYNET_FIXED_DECIMAL_H
#define SKYNET_FIXED_DECIMAL_H
#include <stdint.h>
typedef struct { int64_t m; int8_t e; uint32_t unit; } fixed_decimal_t;
static inline fixed_decimal_t fd_make(int64_t m, int8_t e, uint32_t u) { fixed_decimal_t r = {m, e, u}; return r; }
#endif
