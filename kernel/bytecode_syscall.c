#include <stdint.h>
void bytecode_loop(uint8_t *bc, uint32_t len) {
    for (uint32_t i = 0; i < len; i++) {
        if (bc[i] == 0x01) { /* syscall */ }
    }
}
