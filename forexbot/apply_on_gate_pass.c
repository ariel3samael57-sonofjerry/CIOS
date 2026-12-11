#include <stdint.h>

int apply_on_gate_pass(const uint8_t *evidence, size_t len) {
    if (len < 8 || evidence[0] != 1) return 0;
    (void)evidence; (void)len;
    return 1; /* evidence-backed strategy PR gate */
}
