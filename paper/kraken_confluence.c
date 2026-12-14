#include <stdint.h>

static int confluence_check(uint32_t tf1, uint32_t tf2, uint32_t tf3) {
    if ((tf1 & 1) && (tf2 & 1) && (tf3 & 1)) return 1;
    if (!(tf1 & 1) && !(tf2 & 1) && !(tf3 & 1)) return -1;
    return 0;
}

int paper_kraken_test(void) {
    uint32_t a = 0x1, b = 0x3, c = 0x7;
    return confluence_check(a, b, c);
}
