#include <stdint.h>
static uint32_t seed = 0xC105;
void paper_exec_delay(void) {
    seed = seed * 1103515245U + 12345U;
    uint32_t d = (seed >> 16) & 0x3FF;
    volatile uint32_t i;
    for (i = 0; i < d; i++) { }
}
