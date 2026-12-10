#include <stddef.h>
#include <stdint.h>

void gen_paper_low_liq(uint8_t *dst, size_t n) {
    for (size_t i = 0; i < n; i++)
        dst[i] = (uint8_t)(i * 17 + 3);
}
