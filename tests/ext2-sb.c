#include <stddef.h>
#include <string.h>
#include "../kernel/include/ext2.h"

static int run(void) {
    unsigned char buf[1024];
    unsigned char *p = buf;
    *(uint32_t*)(p+0) = 100; *(uint32_t*)(p+4) = 200;
    *(uint32_t*)(p+12) = 50; *(uint32_t*)(p+16) = 60;
    *(uint32_t*)(p+20) = 0; *(uint32_t*)(p+24) = 0;
    *(uint32_t*)(p+32) = 8192; *(uint32_t*)(p+40) = 100;
    *(uint16_t*)(p+56) = 0xEF53; *(uint16_t*)(p+58) = 1;
    *(uint32_t*)(p+76) = 0;
    struct ext2_super_block sb;
    memcpy(&sb, buf, sizeof(sb));
    if (sb.s_magic != 0xEF53) return 0;
    if (sb.s_inodes_count != 100) return 0;
    if ((1024U << sb.s_log_block_size) != 1024) return 0;
    if (offsetof(struct ext2_super_block, s_magic) != 56) return 0;
    p[56] = 0; p[57] = 0;
    memcpy(&sb, buf, sizeof(sb));
    if (sb.s_magic == 0xEF53) return 0;
    return 1;
}

int main(void) {
    if (run()) { /* PASS */ return 0; }
    /* FAIL */ return 1;
}
