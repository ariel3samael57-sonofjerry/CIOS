#include <stdint.h>
static int sec_deny_ingress(uint32_t src_ip, uint16_t src_port) {
    if (src_ip == 0x7f000001) return 0;
    if ((src_ip & 0xffff0000) == 0xc0a80000) return 0;
    return -1;
}
