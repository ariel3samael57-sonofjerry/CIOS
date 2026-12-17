typedef struct { int64_t v; } fixed_t;
static inline fixed_t fixed_add(fixed_t a, fixed_t b) {
    int64_t r = a.v + b.v;
#include <stdint.h>

typedef int64_t fixed_t;

fixed_t skynet_fixed_add(fixed_t a, fixed_t b);
fixed_t skynet_fixed_sub(fixed_t a, fixed_t b);

    if ((b.v > 0 && r < a.v) || (b.v < 0 && r > a.v)) r = 0;
    return (fixed_t){r};
}
