#include <stddef.h>
void hdl_gate_and(char *buf, size_t n) {
    if (n > 8) {
        buf[0] = 'A'; buf[1] = 'N'; buf[2] = 'D'; buf[3] = '\0';
    }
}
