#include <stdint.h>
int boot_sector_parse(const uint8_t *buf, size_t len);
int main(void) {
    uint8_t b[512] = {0};
    b[510] = 0x55; b[511] = 0xAA;
    return boot_sector_parse(b, 512) != 0;
}
