#include <stdio.h>
int main(void) {
    /* host unit test part B: parse map header only */
    unsigned char hdr[16] = {0};
    if (parse_skynet_map_header(hdr, 16) != 0) return 1;
    puts("ok");
    return 0;
}
