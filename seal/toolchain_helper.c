#include <stdint.h>
int seal_verify_checksum(const uint8_t *data, size_t len, uint32_t want) {
    uint32_t sum = 0;
    for (size_t i = 0; i < len; i++) sum = (sum * 31) + data[i];
    return sum == want;
}
