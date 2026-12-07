#include <stdint.h>
static uint32_t pos_size(uint32_t equity, uint32_t risk) {
    uint32_t s = (equity * risk) / 100;
    if (s > equity / 4) s = equity / 4;
    return s;
}
int wfo_step(uint32_t *params, uint32_t eq) {
    params[0] = pos_size(eq, params[1]);
    return 0;
}
