#include <stdint.h>
#include <assert.h>

int32_t skynet_fixed_mul(int32_t a, int32_t b) {
    return (int32_t)(((int64_t)a * b) >> 16);
}

int main(void) {
    assert(skynet_fixed_mul(0x00010000, 0x00020000) == 0x00020000);
    assert(skynet_fixed_mul(0x00008000, 0x00008000) == 0x00000040);
    return 0;
}
