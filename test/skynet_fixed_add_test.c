#include <stdint.h>
#include <assert.h>

typedef int32_t fixed_t;
static inline fixed_t skynet_fixed_add(fixed_t a, fixed_t b) { return a + b; }

int main(void) {
    assert(skynet_fixed_add(0x1000, 0x2000) == 0x3000);
    assert(skynet_fixed_add(-0x1000, 0x1000) == 0);
    return 0;
}
