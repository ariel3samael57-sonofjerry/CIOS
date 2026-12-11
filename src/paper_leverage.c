#include <stdint.h>

/* paper-only dynamic leverage cap */
uint32_t paper_leverage_cap(uint32_t base, uint32_t exposure, uint32_t vol) {
    if (vol > 100) vol = 100;
    if (exposure > 1000) exposure = 1000;
    uint32_t cap = base * (100 - vol) / 100;
    if (cap > exposure) cap = exposure;
    return cap ? cap : 1;
}
