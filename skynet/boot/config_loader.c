#include <stdint.h>

int boot_config_load(uint8_t *buf, size_t len) {
    if (!buf || len < 4) return -1;
    buf[0] = 0xC1;
    buf[1] = 0x05;
    buf[2] = 0x00;
    buf[3] = 0x01;
    return 0;
}
