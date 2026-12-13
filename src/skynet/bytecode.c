#include <stdint.h>

static void kernel_syscall(uint8_t op) { (void)op; }

void skynet_bytecode_loop(uint8_t *pc) {
    for (;;) {
        uint8_t op = *pc++;
        if (op == 0) break;
        if (op == 1) kernel_syscall(1);
        /* interpret next */
    }
}
