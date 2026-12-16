#include <assert.h>
#include "skynet_bytecode.h"

int main(void) {
    uint8_t code[] = {OP_JMP, 0xFF, 0xFF};
    int pc = 0;
    int err = skynet_exec_jump(code, sizeof(code), &pc);
    assert(err == SKYNET_ERR_JUMP_OOB);
    assert(pc == 0);

    uint8_t code2[] = {OP_JMP, 0x00, 0x01};
    pc = 0;
    err = skynet_exec_jump(code2, sizeof(code2), &pc);
    assert(err == 0);
    assert(pc == 1);

    return 0;
}
