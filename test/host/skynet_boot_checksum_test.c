#include <assert.h>
#include "../src/skynet/boot_checksum.h"

int main(void) {
    uint8_t data[4] = {0x01, 0x02, 0x03, 0x04};
    uint32_t sum = skynet_boot_checksum(data, sizeof(data));
    assert(sum != 0);
    return 0;
}
