#include <stdint.h>
/* paper-only correlation decay tracker for fitness */
static uint32_t decay(uint32_t fit, uint32_t corr) {
    if (corr > 100) corr = 100;
    return (fit * (100 - corr)) / 100;
}
