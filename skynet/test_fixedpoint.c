#include <stdint.h>

typedef int32_t fixed_t;
#define FIXED_SHIFT 16

static inline fixed_t fixed_add(fixed_t a, fixed_t b) { return a + b; }

int main(void) {
    fixed_t a = 1 << FIXED_SHIFT;
    fixed_t b = 2 << FIXED_SHIFT;
    fixed_t r = fixed_add(a, b);
    if (r != (3 << FIXED_SHIFT)) return 1;
    return 0;
}
