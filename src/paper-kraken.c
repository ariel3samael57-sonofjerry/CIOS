#include <stdint.h>
static uint64_t sessions[4];
void kraken_attrib(uint64_t s, uint64_t p) {
    if (s < 4) sessions[s] += p;
}
uint64_t kraken_total(void) {
    uint64_t t = 0;
    for (uint8_t i = 0; i < 4; i++) t += sessions[i];
    return t;
}
