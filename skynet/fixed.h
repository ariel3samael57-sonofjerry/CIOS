#ifndef SKYNET_FIXED_H
#define SKYNET_FIXED_H

#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

typedef int32_t fixed16_t;
typedef int64_t fixed32_t;

#define FIXED16_FRAC_BITS 16
#define FIXED16_ONE       ((fixed16_t)(1 << FIXED16_FRAC_BITS))
#define FIXED32_FRAC_BITS 32
#define FIXED32_ONE       ((fixed32_t)(1ULL << FIXED32_FRAC_BITS))

static inline fixed16_t fixed16_from_int(int32_t x)
{
    return x << FIXED16_FRAC_BITS;
}

static inline int32_t fixed16_to_int(fixed16_t x)
{
    return x >> FIXED16_FRAC_BITS;
}

static inline fixed16_t fixed16_add(fixed16_t a, fixed16_t b)
{
    return a + b;
}

static inline fixed16_t fixed16_sub(fixed16_t a, fixed16_t b)
{
    return a - b;
}

static inline fixed16_t fixed16_mul(fixed16_t a, fixed16_t b)
{
    return (fixed16_t)(((int64_t)a * (int64_t)b) >> FIXED16_FRAC_BITS);
}

static inline fixed16_t fixed16_div(fixed16_t a, fixed16_t b)
{
    return (fixed16_t)(((int64_t)a << FIXED16_FRAC_BITS) / b);
}

static inline fixed32_t fixed32_from_int(int64_t x)
{
    return x << FIXED32_FRAC_BITS;
}

static inline int64_t fixed32_to_int(fixed32_t x)
{
    return x >> FIXED32_FRAC_BITS;
}

static inline fixed32_t fixed32_add(fixed32_t a, fixed32_t b)
{
    return a + b;
}

static inline fixed32_t fixed32_sub(fixed32_t a, fixed32_t b)
{
    return a - b;
}

static inline fixed32_t fixed32_mul(fixed32_t a, fixed32_t b)
{
    __int128 prod = (__int128)a * (__int128)b;
    return (fixed32_t)(prod >> FIXED32_FRAC_BITS);
}

static inline fixed32_t fixed32_div(fixed32_t a, fixed32_t b)
{
    __int128 num = (__int128)a << FIXED32_FRAC_BITS;
    return (fixed32_t)(num / b);
}

#ifdef __cplusplus
}
#endif

#endif /* SKYNET_FIXED_H */
#ifndef SKYNET_FIXED_H
#define SKYNET_FIXED_H
#include <stdint.h>
typedef int64_t fixed_t;
static inline fixed_t fixed_add(fixed_t a, fixed_t b) { return a + b; }
static inline fixed_t fixed_mul(fixed_t a, fixed_t b) { return (a * b) >> 32; }
#endif
