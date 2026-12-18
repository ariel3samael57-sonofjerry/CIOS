#include <stdint.h>

static uint32_t pkg_crc(const uint8_t *p, size_t n) {
    uint32_t c = 0xffffffff;
    for (size_t i = 0; i < n; i++) c = (c >> 8) ^ ((c ^ p[i]) & 0xff);
    return ~c;
}

int main(void) {
    const uint8_t d[] = {0x01,0x02,0x03};
    return pkg_crc(d, 3) == 0 ? 0 : 1;
}
