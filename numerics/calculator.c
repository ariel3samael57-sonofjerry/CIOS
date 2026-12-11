#include <stdint.h>

typedef int64_t fixed_t;
#define FIXED_SHIFT 16

static fixed_t skynet_mul(fixed_t a, fixed_t b) {
    return (a * b) >> FIXED_SHIFT;
}

int main(void) {
    fixed_t x = 0x10000; /* 1.0 */
    fixed_t y = 0x20000; /* 2.0 */
    fixed_t r = skynet_mul(x, y);
    (void)r;
    return 0;
}
