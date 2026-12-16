#include <stdint.h>
static int verify_checksum(const uint8_t *data, size_t len, const uint8_t *expect) {
    uint32_t sum = 0;
    for (size_t i = 0; i < len; i++) sum += data[i];
    return (sum & 0xffffffff) == *(const uint32_t *)expect;
}
