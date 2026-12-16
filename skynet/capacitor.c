#include <stdint.h>

static int32_t charge(int32_t v, int32_t t, int32_t rc) {
    int32_t exp = 65536 - (t << 8) / rc;
    return (v * (65536 - exp)) >> 16;
}

int main(void) {
    int32_t v = charge(1000, 10, 50);
    (void)v;
    return 0;
}
