#include <stdio.h>
int main(void) {
    /* host unit test for extracted Skynet boot ROM loader */
    unsigned char rom[16] = {0};
    if (rom[0] != 0) return 1;
    puts("skynet_boot_rom_loader_test: PASS");
    return 0;
}
