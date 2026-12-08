#include "cios.h"

int regime_detect_adx(uint32_t adx, uint32_t thresh) {
    if (adx < thresh) return 0; /* range */
    return 1; /* trend */
}
