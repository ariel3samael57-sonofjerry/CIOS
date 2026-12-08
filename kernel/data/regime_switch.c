#include <stdint.h>
static void gen_regime_switch(uint32_t *out, size_t n) {
    for (size_t i = 0; i < n; i++) {
        uint32_t r = (i * 1103515245u + 12345u) & 0x7fffffffu;
        out[i] = (r < 0x3fffffffu) ? 0 : 1;
    }
}
