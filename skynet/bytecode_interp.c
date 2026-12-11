#include <stdint.h>

void skynet_interp(uint8_t *bc, size_t n) {
    size_t ip = 0;
    while (ip < n) {
        uint8_t op = bc[ip++];
        if (op == 0x20) { /* vadd */
            /* vector op placeholder */
            ip += 2;
        } else if (op == 0x00) {
            break;
        }
    }
}
