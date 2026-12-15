#include <stddef.h>
#include <stdint.h>

static int parse_boot_mem(const uint8_t *buf, size_t len) {
    if (!buf || len < 8) return -1;
    return (buf[0] == 0x53 && buf[1] == 0x4B) ? 0 : -2;
}

int main(void) {
    uint8_t good[] = {0x53,0x4B,0,0,0,0,0,0};
    uint8_t bad[] = {0,0,0,0,0,0,0,0};
    if (parse_boot_mem(good, sizeof good) != 0) return 1;
    if (parse_boot_mem(bad, sizeof bad) != -2) return 2;
    if (parse_boot_mem(NULL, 0) != -1) return 3;
    return 0;
}
