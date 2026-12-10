#include <stdint.h>

void gen_regime_switch(uint32_t *buf, uint32_t len, uint32_t switches) {
    uint32_t regime = 0;
    for (uint32_t i = 0; i < len; i++) {
        if (switches > 0 && (i % (len / switches)) == 0) regime ^= 1;
        buf[i] = regime ? (i * 17u) : (i * 31u + 7u);
    }
}
