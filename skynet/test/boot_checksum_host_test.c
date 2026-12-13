#include <stdint.h>
#include <assert.h>

static uint32_t boot_checksum(const uint8_t *p, size_t n) {
    uint32_t s = 0;
    for (size_t i = 0; i < n; i++) s += p[i];
    return s;
}

int main(void) {
    uint8_t d[] = {1,2,3};
    assert(boot_checksum(d, 3) == 6);
    return 0;
}
