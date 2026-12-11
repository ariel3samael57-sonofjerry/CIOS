#include <stdint.h>
#include <assert.h>

uint32_t skynet_boot_checksum(const uint8_t *data, size_t len);

int main(void) {
    assert(skynet_boot_checksum(NULL, 0) == 0);
    uint8_t z[1] = {0};
    assert(skynet_boot_checksum(z, 1) == 0);
    uint8_t f[1] = {0xff};
    assert(skynet_boot_checksum(f, 1) == 0xff);
    uint8_t b[2] = {0x01, 0xff};
    assert(skynet_boot_checksum(b, 2) == 0x00);
    return 0;
}
