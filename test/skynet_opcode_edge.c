#include <assert.h>
#include "../skynet/bytecode.h"

int main(void) {
    skynet_vm vm = {0};
    uint8_t code[] = {0xFF, 0x00};
    int r = skynet_dispatch(&vm, code, 2);
    assert(r == SKYNET_ERR_BADOP);
    uint8_t code2[] = {0x01};
    r = skynet_dispatch(&vm, code2, 0);
    assert(r == SKYNET_ERR_TRUNC);
    return 0;
}
