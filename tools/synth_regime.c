#include <stdint.h>

void synth_regime_switch(uint32_t *out, size_t n, uint32_t seed) {
    uint32_t s = seed;
    for (size_t i = 0; i < n; i++) {
        s = s * 1103515245u + 12345u;
        out[i] = (s >> 16) & 0xFFFF;
        if (i > 0 && (s & 0xFF) < 8) out[i] ^= 0x8000;
    }
}
