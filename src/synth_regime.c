#include <stdint.h>
static uint32_t synth_rare(uint32_t seed) {
    uint32_t x = seed * 1103515245u + 12345u;
    return (x >> 16) & 0x7FFF;
}
int main(void) { return (int)synth_rare(0xC105); }
