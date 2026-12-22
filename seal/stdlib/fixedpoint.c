typedef struct { int64_t v; int shift; } fixed_t;
static inline fixed_t fixed_add(fixed_t a, fixed_t b) { return (fixed_t){a.v + b.v, a.shift}; }
static inline fixed_t fixed_mul(fixed_t a, fixed_t b) { return (fixed_t){(a.v * b.v) >> a.shift, a.shift}; }
#include <stdint.h>

typedef int64_t fixed_t;
#define FIXED_SCALE 1000000LL

static inline fixed_t fixed_add(fixed_t a, fixed_t b) { return a + b; }
static inline fixed_t fixed_sub(fixed_t a, fixed_t b) { return a - b; }
static inline fixed_t fixed_mul(fixed_t a, fixed_t b) { return (a * b) / FIXED_SCALE; }
static inline fixed_t fixed_div(fixed_t a, fixed_t b) { return (a * FIXED_SCALE) / b; }
