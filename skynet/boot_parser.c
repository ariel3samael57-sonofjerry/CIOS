#include <stdint.h>

int boot_parse(const uint8_t *buf, size_t len) {
    if (!buf || len < 4) return -1;
    if (buf[0] != 0x7F || buf[1] != 'E') return -2;
    return 0;
}
