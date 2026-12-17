#include <stdint.h>

void skynet_m0_bytecode_loop(uint8_t *bc, size_t len) {
    size_t pc = 0;
    while (pc < len) {
        uint8_t op = bc[pc++];
        switch (op) {
        case 0: break;
        default: break;
        }
    }
}
