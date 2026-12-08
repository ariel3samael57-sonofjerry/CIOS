#include "skynet.h"
#include <assert.h>

int main(void) {
    uint8_t bc[] = {0x10, 0x00, 0x01, 0xFF};
    skynet_vm_t vm = {0};
    int r = skynet_exec(&vm, bc, sizeof bc);
    assert(r == SKYNET_ERR_LOOP);
    return 0;
}
