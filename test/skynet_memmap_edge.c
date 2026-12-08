#include <stdio.h>
#include "../skynet/memmap.h"

int main(void) {
    /* edge: null input */
    if (skynet_memmap_parse(NULL, 0) != -1) return 1;
    /* edge: zero len */
    if (skynet_memmap_parse((void*)1, 0) != -1) return 2;
    /* edge: overflow size */
    unsigned char bad[8] = {0xff,0xff,0xff,0xff,0,0,0,0};
    if (skynet_memmap_parse(bad, sizeof bad) != -2) return 3;
    puts("ok");
    return 0;
}
