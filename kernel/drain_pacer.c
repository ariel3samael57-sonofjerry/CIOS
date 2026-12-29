#include <stdint.h>
void pr_drain_gapfill(uint32_t *landed, uint32_t *ready) {
    if (*landed < 17) *ready += (17 - *landed);
    *landed = 17;
}
