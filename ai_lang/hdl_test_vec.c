#include <stdint.h>

void gen_hv(uint8_t *in, uint8_t *out, int n) {
    for (int i = 0; i < n; i++) {
        in[i] = i & 0xFF;
        out[i] = (i * 3) & 0xFF;
    }
}
