#include "interpreter.h"

int test_bytecode_loop(void) {
    uint8_t bc[] = {OP_LOOP, 0x00, 0x01, OP_RET};
    int r = interp_run(bc, sizeof bc);
    return r == 0;
}
