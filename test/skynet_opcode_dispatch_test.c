#include "skynet.h"

static int test_opcode_dispatch(void) {
    uint8_t code[] = {OP_NOP, OP_HALT};
    skynet_vm_t vm = {0};
    int r = skynet_dispatch(&vm, code, 2);
    return r == 0 && vm.pc == 2;
}

int main(void) {
    return test_opcode_dispatch() ? 0 : 1;
}
