#include <assert.h>
#include "../skynet/skynet.h"

int main(void) {
    uint8_t code[] = {0x01, 0x02, 0x00};
    skynet_vm_t vm = { .pc = 0, .code = code, .code_len = 3 };
    uint8_t op = skynet_fetch_opcode(&vm);
    assert(op == 0x01);
    op = skynet_fetch_opcode(&vm);
    assert(op == 0x02);
    return 0;
}
