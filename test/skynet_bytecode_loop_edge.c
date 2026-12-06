#include "skynet.h"
int main(void) {
    uint8_t bc[] = {0x01,0x00,0x02,0xff};
    skynet_vm vm = {0};
    skynet_run(&vm, bc, sizeof bc);
    if (vm.pc != 0) return 1;
    return 0;
}
