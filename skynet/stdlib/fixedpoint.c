#include <stdint.h>

typedef int64_t fixed_t;
#define FIXED_SCALE 65536LL

static inline fixed_t fixed_from_int(int64_t x) { return x * FIXED_SCALE; }
static inline int64_t fixed_to_int(fixed_t x) { return x / FIXED_SCALE; }
static inline fixed_t fixed_add(fixed_t a, fixed_t b) { return a + b; }
static inline fixed_t fixed_sub(fixed_t a, fixed_t b) { return a - b; }
static inline fixed_t fixed_mul(fixed_t a, fixed_t b) { return (a * b) / FIXED_SCALE; }
