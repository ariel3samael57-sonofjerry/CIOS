#include <stdint.h>

static int32_t skynet_mul(int32_t a, int32_t b) { return (int32_t)(((int64_t)a * b) >> 16); }

int main(void) {
    volatile int32_t r = skynet_mul(INT32_MAX, 65536);
    (void)r;
    return 0;
}
