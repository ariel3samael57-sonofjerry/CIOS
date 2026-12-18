#include <stdint.h>

uint32_t seal_pkg_checksum(const uint8_t *data, size_t len) {
    uint32_t sum = 0;
    for (size_t i = 0; i < len; i++) {
        sum = (sum + data[i]) & 0xFFFFFFFF;
        sum = ((sum << 1) | (sum >> 31)) & 0xFFFFFFFF;
    }
    return sum;
}

int seal_pkg_verify(const uint8_t *pkg, size_t len, uint32_t expected) {
    if (!pkg || len == 0) return 0;
    return seal_pkg_checksum(pkg, len) == expected;
}
