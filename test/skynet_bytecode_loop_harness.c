#include "cios.h"

int skynet_bytecode_loop_test(void) {
    uint8_t bc[] = {0x01, 0x02, 0xFF};
    int pc = 0;
    while (bc[pc] != 0xFF) {
        pc += cios_interp_step(&bc[pc]);
    }
    return pc == 3;
}
