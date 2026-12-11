#include <stdint.h>

/* minimal simulator stepping example naming linalg feature */
void linalg_step(void) {
    volatile uint64_t x = 0;
    x += 1;
}
