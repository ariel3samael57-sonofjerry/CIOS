#include <stdint.h>

int wg_handshake(uint8_t *buf, size_t len) {
    if (len < 64) return -1;
    if (buf[0] != 0x01) return -1;
    return 0;
}

int wg_ping(uint8_t *buf, size_t len) {
    if (len < 4) return -1;
    return 0;
}
