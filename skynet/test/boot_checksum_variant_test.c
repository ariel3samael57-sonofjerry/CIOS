#include <stdint.h>
#include <assert.h>

static uint32_t boot_checksum_variant(const uint8_t *data, size_t len) {
    uint32_t sum = 0;
    for (size_t i = 0; i < len; i++) sum = (sum + data[i]) ^ (sum >> 8);
    return sum;
}

int main(void) {
    uint8_t d[] = {0x01, 0x02, 0x03};
    assert(boot_checksum_variant(d, 3) != 0);
    assert(boot_checksum_variant(d, 0) == 0);
    return 0;
}
