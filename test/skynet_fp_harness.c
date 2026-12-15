#include <stdint.h>
#include <assert.h>
static int64_t skynet_mul(int64_t a, int64_t b) { return (a * b) >> 32; }
int main(void) {
    assert(skynet_mul(0x100000000LL, 0x100000000LL) == 0x100000000LL);
    assert(skynet_mul(0x200000000LL, 0x40000000LL) == 0x80000000LL);
    return 0;
}
