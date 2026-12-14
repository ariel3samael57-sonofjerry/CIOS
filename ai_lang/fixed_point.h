typedef int64_t fixed_t;
#define FIXED_SHIFT 16
static inline fixed_t fixed_from_int(int64_t x) { return x << FIXED_SHIFT; }
static inline fixed_t fixed_add(fixed_t a, fixed_t b) { return a + b; }
static inline fixed_t fixed_mul(fixed_t a, fixed_t b) { return (a * b) >> FIXED_SHIFT; }
